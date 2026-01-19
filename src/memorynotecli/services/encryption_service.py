import subprocess
import os
import shutil
from pathlib import Path
from typing import Optional, List, Tuple
import base64

from memorynotecli.config import load_config, save_config

def get_age_binary() -> Optional[str]:
    return shutil.which("age")

def get_age_keygen_binary() -> Optional[str]:
    return shutil.which("age-keygen")

def check_age_installed() -> bool:
    return bool(get_age_binary() and get_age_keygen_binary())

def get_ssh_keys() -> List[str]:
    """Returns list of public key paths found in ~/.ssh"""
    ssh_dir = Path.home() / ".ssh"
    if not ssh_dir.exists():
        return []
    
    # Prioritize ed25519
    keys = []
    for f in ssh_dir.glob("*.pub"):
        keys.append(str(f))
    return sorted(keys, key=lambda x: "ed25519" not in x) # Put ed25519 first (False < True) -> Wait, True sorts last? No.
    # "ed25519" in "id_rsa.pub" -> False. "ed25519" in "id_ed25519.pub" -> True.
    # key=False comes before key=True.
    # So "id_rsa.pub" comes before "id_ed25519.pub". 
    # Logic in sorted for bool is False(0), True(1).
    # We want ed25519 first. So we want it to be smaller.
    # key=lambda x: 0 if "ed25519" in x else 1
    
    return sorted(keys, key=lambda x: 0 if "ed25519" in x else 1)

def generate_key_pair(output_path: Path) -> Tuple[str, str]:
    """Generates a key pair using age-keygen. Returns (pub, priv_path)."""
    if not get_age_keygen_binary():
        raise RuntimeError("age-keygen not found")
        
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Generate key file
    cmd = [get_age_keygen_binary(), "-o", str(output_path)]
    subprocess.check_call(cmd)
    
    # Read public key from output (it is printed to stderr usually, but also stored in file as comment?)
    # age-keygen file format:
    # # created: ...
    # # public key: age1...
    # AGE-SECRET-KEY-1...
    
    pub_key = ""
    with open(output_path, "r") as f:
        for line in f:
            if line.startswith("# public key:"):
                pub_key = line.split(":", 1)[1].strip()
                break
                
    if not pub_key:
        # Fallback: run age-keygen -y output_path
        cmd_y = [get_age_keygen_binary(), "-y", str(output_path)]
        pub_key = subprocess.check_output(cmd_y).decode().strip()
        
    return pub_key, str(output_path)

def encrypt_content(content: str, recipient: str) -> bytes:
    """Encrypts content using age. Recipient can be a pubkey or path to ssh pub key file (if using -R)."""
    age_bin = get_age_binary()
    if not age_bin:
         # Fallback for dev/test if age missing? No, user requirements say wrap age.
         # Raise error.
         raise RuntimeError("age binary not found")
         
    # If recipient is a file path, use -R, if it looks like age1... use -r, if ssh-ed25519... use -r (wait, ssh pub keys need -R usually)
    # Actually age -r supports ssh keys as strings if they are age keys.
    # Usage: age -r "age1..." OR age -R /path/to/key.pub
    
    args = [age_bin]
    
    if os.path.exists(recipient): # It's a file
        args.extend(["-R", recipient])
    elif recipient.startswith("age1"): # age native dict
        args.extend(["-r", recipient])
    elif recipient.startswith("ssh-"): # SSH public key content
        # Pass as argument? `age` typically wants files for SSH keys via -R or -r with proper format.
        # But `age` manual says: "-r RECIPIENT: Encrypt to the specified RECIPIENT. Can be an age public key or an SSH public key."
        args.extend(["-r", recipient])
    else:
        # Assume it's an age key or something valid
        args.extend(["-r", recipient])
        
    args.append("--armor") # Output ASCII armored
    
    process = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    out, err = process.communicate(input=content.encode("utf-8"))
    
    if process.returncode != 0:
        raise RuntimeError(f"Encryption failed: {err.decode()}")
        
    return out # This is armored text (bytes)

def decrypt_content(encrypted_data: bytes, identity_file: Optional[str] = None) -> str:
    """Decrypts content. If identity_file provided, uses -i."""
    age_bin = get_age_binary()
    if not age_bin:
         raise RuntimeError("age binary not found")
         
    args = [age_bin, "-d"]
    if identity_file and os.path.exists(identity_file):
        args.extend(["-i", identity_file])
    else:
        # If no identity file explicit, age tries to use default keys or ssh keys?
        # Age defaults to ~/.config/age/keys.txt if no identity.
        # For SSH keys, user might need to pass them.
        # We should try to find reasonable defaults: 
        # ~/.ssh/id_ed25519 and the internal key ~/.memorynote/memorynote.key
        
        # Try internal key first
        internal_key = Path.home() / ".memorynote" / "memorynote.key"
        if internal_key.exists():
             args.extend(["-i", str(internal_key)])
             
        # Also try default ssh keys
        ssh_key = Path.home() / ".ssh" / "id_ed25519"
        if ssh_key.exists():
            args.extend(["-i", str(ssh_key)])
            
    # If data is bytes, decode to string? No, subprocess wants bytes input.
    
    process = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    out, err = process.communicate(input=encrypted_data)
    
    if process.returncode != 0:
         raise RuntimeError(f"Decryption failed: {err.decode()}")
         
    return out.decode("utf-8")
