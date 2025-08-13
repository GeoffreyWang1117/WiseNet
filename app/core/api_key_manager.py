"""
WiseNet (CollectiveRAG) - API密钥加密存储模块
使用AES对称加密算法安全存储API密钥
"""

import os
import json
import base64
import hashlib
from typing import Dict, Optional
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


class APIKeyManager:
    """API密钥管理器 - 负责加密存储和读取外部服务商API密钥"""

    def __init__(self, storage_path: str = "data/api_keys.enc"):
        self.storage_path = storage_path
        self.ensure_data_directory()

    def ensure_data_directory(self):
        """确保数据目录存在"""
        storage_dir = os.path.dirname(self.storage_path)
        if storage_dir:  # 只有当目录路径不为空时才创建
            os.makedirs(storage_dir, exist_ok=True)

    def _derive_key(self, password: str, salt: bytes) -> bytes:
        """从密码派生加密密钥"""
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        return base64.urlsafe_b64encode(kdf.derive(password.encode()))

    def _get_master_key(self) -> str:
        """获取主密钥（基于系统信息生成）"""
        # 使用系统特征生成唯一主密钥
        system_info = f"{os.getenv('USER', 'wisenet')}-{os.getenv('HOME', '/tmp')}"
        return hashlib.sha256(system_info.encode()).hexdigest()[:32]

    def encrypt_api_keys(self, api_keys: Dict[str, str]) -> bool:
        """加密并保存API密钥"""
        try:
            master_key = self._get_master_key()
            salt = os.urandom(16)  # 生成随机盐

            # 派生加密密钥
            key = self._derive_key(master_key, salt)
            fernet = Fernet(key)

            # 加密API密钥数据
            data = {
                "salt": base64.b64encode(salt).decode(),
                "encrypted_keys": fernet.encrypt(
                    json.dumps(api_keys).encode()
                ).decode(),
            }

            # 保存到文件
            with open(self.storage_path, "w") as f:
                json.dump(data, f)

            return True
        except Exception as e:
            print(f"❌ API密钥加密失败: {e}")
            return False

    def decrypt_api_keys(self) -> Dict[str, str]:
        """解密并读取API密钥"""
        try:
            if not os.path.exists(self.storage_path):
                return {}

            with open(self.storage_path, "r") as f:
                data = json.load(f)

            master_key = self._get_master_key()
            salt = base64.b64decode(data["salt"])

            # 派生解密密钥
            key = self._derive_key(master_key, salt)
            fernet = Fernet(key)

            # 解密API密钥
            encrypted_keys = data["encrypted_keys"].encode()
            decrypted_data = fernet.decrypt(encrypted_keys)

            return json.loads(decrypted_data.decode())
        except Exception as e:
            print(f"❌ API密钥解密失败: {e}")
            return {}

    def save_api_key(self, provider: str, api_key: str) -> bool:
        """保存单个API密钥"""
        current_keys = self.decrypt_api_keys()
        current_keys[provider] = api_key
        return self.encrypt_api_keys(current_keys)

    def get_api_key(self, provider: str) -> Optional[str]:
        """获取单个API密钥"""
        keys = self.decrypt_api_keys()
        return keys.get(provider)

    def remove_api_key(self, provider: str) -> bool:
        """删除单个API密钥"""
        current_keys = self.decrypt_api_keys()
        if provider in current_keys:
            del current_keys[provider]
            return self.encrypt_api_keys(current_keys)
        return True

    def list_providers(self) -> list:
        """列出已配置的服务商"""
        keys = self.decrypt_api_keys()
        return list(keys.keys())

    def mask_key(self, api_key: str) -> str:
        """遮盖API密钥显示（仅显示前4位和后4位）"""
        if not api_key or len(api_key) < 8:
            return "****"
        return f"{api_key[:4]}****{api_key[-4:]}"
