"""
Network Utilities
Handles socket operations for file transfer
"""

import socket
import pickle
import threading
from queue import Queue


class SecureSender:
    """Handles secure file sending"""
    
    def __init__(self, progress_callback=None, status_callback=None):
        self.progress_callback = progress_callback
        self.status_callback = status_callback
        self.is_sending = False
        self.is_cancelled = False # NAYA: Cancel button ke liye tracker
        
    def check_connection(self, host, port):
        """Check if receiver is online before sending data"""
        try:
            self._update_status("Checking connection...")
            test_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            test_socket.settimeout(5)
            test_socket.connect((host, int(port)))
            test_socket.close()
            self._update_status("Receiver is online! Ready to send.")
            return True, "Connected!"
        except ConnectionRefusedError:
            self._update_status("Connection Refused! Receiver might be offline or Firewall blocked.")
            return False, "Connection Refused! Is receiver running? OR blocked by Admin/Firewall."
        except socket.timeout:
            self._update_status("Connection Timeout! Receiver not responding.")
            return False, "Timeout! Receiver took too long to reply."
        except Exception as e:
            self._update_status(f"Connection Error: {str(e)}")
            return False, f"Error: {str(e)}"
        
    def send_file(self, file_path, host, port, public_key):
        """Send encrypted file to receiver"""
        self.is_sending = True
        self.is_cancelled = False # Har naye send mein cancel reset karna zaroori hai
        try:
            from core.crypto_utils import generate_aes_key, encrypt_aes_key, calculate_hash
            from cryptography.fernet import Fernet
            import os
            
            self._update_status("Calculating file hash...")
            original_hash = calculate_hash(file_path)
            
            self._update_status("Generating encryption key...")
            aes_key = generate_aes_key()
            
            self._update_status("Encrypting file...")
            with open(file_path, 'rb') as f:
                file_data = f.read()
            
            cipher = Fernet(aes_key)
            encrypted_data = cipher.encrypt(file_data)
            
            self._update_status("Encrypting AES key...")
            encrypted_aes_key = encrypt_aes_key(aes_key, public_key)
            
            # Prepare package
            data_package = {
                'filename': os.path.basename(file_path),
                'encrypted_data': encrypted_data,
                'encrypted_key': encrypted_aes_key,
                'original_hash': original_hash,
                'file_size': len(file_data)
            }
            
            # Connect and send
            self._update_status("Connecting to receiver...")
            client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            client_socket.settimeout(30)
            client_socket.connect((host, int(port)))
            
            serialized_data = pickle.dumps(data_package)
            total_size = len(serialized_data)
            
            self._update_status("Sending data...")
            
            # Send size first
            client_socket.sendall(total_size.to_bytes(8, 'big'))
            
            # Send data with progress (FAST TUNNEL + CANCEL CHECK)
            sent = 0
            chunk_size = 1048576 
            while sent < total_size:
                
                # NAYA: Har chunk bhejelne se pehle check karega ke cancel to nahi hua?
                if self.is_cancelled:
                    client_socket.close()
                    self.is_sending = False
                    return False, "Transfer Cancelled by User!"
                
                chunk = serialized_data[sent:sent + chunk_size]
                client_socket.sendall(chunk)
                sent += len(chunk)
                progress = (sent / total_size) * 100
                self._update_progress(progress)
            
            # Wait for confirmation
            self._update_status("Waiting for confirmation...")
            confirmation = client_socket.recv(1024).decode()
            
            client_socket.close()
            self.is_sending = False
            
            self._update_status(f"Transfer complete! {confirmation}")
            self._update_progress(100)
            
            return True, confirmation
            
        except socket.timeout:
            self.is_sending = False
            return False, "Connection Timeout! The receiver took too long to reply."
        except ConnectionRefusedError:
            self.is_sending = False
            return False, "Connection Refused! Is the receiver running? OR blocked by Admin/Firewall."
        except PermissionError:
            self.is_sending = False
            return False, "Admin Access Denied! The network is blocking the connection."
        except Exception as e:
            self.is_sending = False
            return False, f"Error: {str(e)}"
    
    def _update_progress(self, value):
        if self.progress_callback:
            self.progress_callback(value)
    
    def _update_status(self, message):
        if self.status_callback:
            self.status_callback(message)


class SecureReceiver:
    """Handles secure file receiving"""
    
    def __init__(self, progress_callback=None, status_callback=None, file_received_callback=None):
        self.progress_callback = progress_callback
        self.status_callback = status_callback
        self.file_received_callback = file_received_callback
        self.is_listening = False
        self.server_socket = None
        
    def start_listening(self, port, private_key, output_dir):
        """Start listening for incoming files"""
        self.is_listening = True
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.bind(('0.0.0.0', int(port)))
        self.server_socket.listen(1)
        self.server_socket.settimeout(1)
        
        while self.is_listening:
            try:
                self._update_status("Waiting for connection...")
                client_socket, address = self.server_socket.accept()
                self._update_status(f"Connected to: {address}")
                
                # Receive in a separate thread
                thread = threading.Thread(
                    target=self._receive_file,
                    args=(client_socket, private_key, output_dir),
                    daemon=True
                )
                thread.start()
                
            except socket.timeout:
                continue
            except Exception as e:
                if self.is_listening:
                    self._update_status(f"Error: {e}")
                    
    def stop_listening(self):
        """Stop listening"""
        self.is_listening = False
        if self.server_socket:
            try:
                self.server_socket.close()
            except:
                pass
        self._update_status("Stopped listening")
    
    def _receive_file(self, client_socket, private_key, output_dir):
        """Receive and decrypt file"""
        try:
            import os
            from core.crypto_utils import decrypt_aes_key, calculate_hash
            from cryptography.fernet import Fernet
            
            # Receive size
            size_bytes = client_socket.recv(8)
            data_size = int.from_bytes(size_bytes, 'big')
            
            self._update_status(f"Receiving {data_size} bytes...")
            
            # Receive data with progress (FAST TUNNEL)
            received_data = b''
            while len(received_data) < data_size:
                chunk = client_socket.recv(1048576) 
                if not chunk:
                    break
                received_data += chunk
                progress = (len(received_data) / data_size) * 80
                self._update_progress(progress)
            
            self._update_status("Decrypting AES key...")
            data_package = pickle.loads(received_data)
            aes_key = decrypt_aes_key(data_package['encrypted_key'], private_key)
            
            self._update_status("Decrypting file...")
            cipher = Fernet(aes_key)
            decrypted_data = cipher.decrypt(data_package['encrypted_data'])
            
            # Save file
            os.makedirs(output_dir, exist_ok=True)
            output_path = os.path.join(output_dir, data_package['filename'])
            
            with open(output_path, 'wb') as f:
                f.write(decrypted_data)
            
            self._update_progress(90)
            
            # Verify integrity
            self._update_status("Verifying integrity...")
            received_hash = calculate_hash(output_path)
            
            if received_hash == data_package['original_hash']:
                status = "SUCCESS: File received and verified"
            else:
                status = "WARNING: File integrity compromised"
            
            # Send confirmation
            client_socket.sendall(status.encode())
            client_socket.close()
            
            self._update_progress(100)
            self._update_status(status)
            
            if self.file_received_callback:
                self.file_received_callback(output_path, data_package, status)
                
        except Exception as e:
            self._update_status(f"Error: {e}")
            self._update_progress(0)
        finally:
            try:
                client_socket.close()
            except:
                pass
    
    def _update_progress(self, value):
        if self.progress_callback:
            self.progress_callback(value)
    
    def _update_status(self, message):
        if self.status_callback:
            self.status_callback(message)