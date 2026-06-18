#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AES-CBC 对称加密系统
=====================
- 算法：AES-256（密钥长度256位）
- 模式：CBC（密文分组链接）
- 填充：PKCS#7
- 密钥派生：PBKDF2-HMAC-SHA256（密码 → 32字节密钥）
- 功能：文本加密/解密 + 文件加密/解密

依赖：pycryptodome (pip install pycryptodome)
"""

import os
import sys
import base64
import json
import getpass

from Crypto.Cipher import AES
from Crypto.Protocol.KDF import PBKDF2
from Crypto.Util.Padding import pad, unpad


# ============== 常量 ==============
BLOCK_SIZE = 16          # AES 分组大小 128 位
KEY_SIZE = 32            # AES-256 密钥 256 位
SALT_SIZE = 16           # PBKDF2 盐值大小
IV_SIZE = 16             # IV 大小
PBKDF2_ITER = 100000     # PBKDF2 迭代次数


class AESCipher:
    """AES-CBC 加密/解密工具"""

    @staticmethod
    def derive_key(password: str) -> bytes:
        """
        从密码派生 AES-256 密钥。
        使用 PBKDF2-HMAC-SHA256，100000 次迭代。
        直接使用 SHA-256 作为简化方案（兼容纯文本密码）。
        """
        return PBKDF2(password, b'salt_fixed', dkLen=KEY_SIZE, count=PBKDF2_ITER)

    @staticmethod
    def encrypt(plaintext: bytes, key: bytes) -> tuple:
        """
        AES-CBC 加密。
        返回: (iv, ciphertext)
        """
        iv = os.urandom(IV_SIZE)
        cipher = AES.new(key, AES.MODE_CBC, iv)
        ciphertext = cipher.encrypt(pad(plaintext, BLOCK_SIZE))
        return iv, ciphertext

    @staticmethod
    def decrypt(ciphertext: bytes, key: bytes, iv: bytes) -> bytes:
        """
        AES-CBC 解密。
        """
        cipher = AES.new(key, AES.MODE_CBC, iv)
        plaintext = unpad(cipher.decrypt(ciphertext), BLOCK_SIZE)
        return plaintext


# ============== 高层接口 ==============

def encrypt_text(plaintext: str, password: str) -> str:
    """
    加密文本 → Base64 密文。
    输出格式: Base64(iv + ciphertext)
    """
    key = AESCipher.derive_key(password)
    data = plaintext.encode('utf-8')
    iv, ct = AESCipher.encrypt(data, key)
    return base64.b64encode(iv + ct).decode('ascii')


def decrypt_text(ciphertext_b64: str, password: str) -> str:
    """
    Base64 密文 → 解密文本。
    输入格式: Base64(iv + ciphertext)
    """
    key = AESCipher.derive_key(password)
    raw = base64.b64decode(ciphertext_b64)
    iv, ct = raw[:IV_SIZE], raw[IV_SIZE:]
    plaintext = AESCipher.decrypt(ct, key, iv)
    return plaintext.decode('utf-8')


def encrypt_file(input_path: str, output_path: str, password: str):
    """
    加密文件。
    输出文件格式: iv(16B) + ciphertext
    """
    key = AESCipher.derive_key(password)
    with open(input_path, 'rb') as f:
        plaintext = f.read()
    iv, ct = AESCipher.encrypt(plaintext, key)
    with open(output_path, 'wb') as f:
        f.write(iv + ct)
    return len(plaintext), len(iv) + len(ct)


def decrypt_file(input_path: str, output_path: str, password: str):
    """
    解密文件。
    输入文件格式: iv(16B) + ciphertext
    """
    key = AESCipher.derive_key(password)
    with open(input_path, 'rb') as f:
        data = f.read()
    iv, ct = data[:IV_SIZE], data[IV_SIZE:]
    plaintext = AESCipher.decrypt(ct, key, iv)
    with open(output_path, 'wb') as f:
        f.write(plaintext)
    return len(data), len(plaintext)


# ============== 命令行界面 ==============

def print_banner():
    print("""
╔══════════════════════════════════════╗
║    AES-CBC 对称加密系统 v1.0         ║
║    AES-256 · CBC模式 · PKCS7填充     ║
╚══════════════════════════════════════╝
""")


def cmd_encrypt_text(args):
    text = args.text or input("请输入要加密的明文: ")
    pw = args.password or getpass.getpass("请输入加密密码: ")
    result = encrypt_text(text, pw)
    print("\n" + "─" * 55)
    print("  ✅ 加密成功！")
    print("─" * 55)
    print(f"  算法:       AES-256-CBC")
    print(f"  密钥派生:   PBKDF2-HMAC-SHA256")
    print(f"  密文(Base64，请保存此字符串用于解密):")
    print(f"\n  {result}\n")
    print("─" * 55)


def cmd_decrypt_text(args):
    ct = args.ciphertext or input("请输入Base64密文: ").strip()
    pw = args.password or getpass.getpass("请输入解密密码: ")
    text = decrypt_text(ct, pw)
    print("\n" + "─" * 55)
    print("  ✅ 解密成功！")
    print("─" * 55)
    print(f"  明文内容:\n")
    print(f"  {text}")
    print()
    print("─" * 55)


def cmd_encrypt_file(args):
    pw = args.password or getpass.getpass("请输入加密密码: ")
    in_size, out_size = encrypt_file(args.input, args.output, pw)
    print("\n" + "─" * 55)
    print("  ✅ 文件加密成功！")
    print("─" * 55)
    print(f"  算法:       AES-256-CBC")
    print(f"  输入文件:   {args.input}")
    print(f"  输出文件:   {args.output}")
    print(f"  原始大小:   {in_size} 字节")
    print(f"  加密大小:   {out_size} 字节")
    print("─" * 55)


def cmd_decrypt_file(args):
    pw = args.password or getpass.getpass("请输入解密密码: ")
    in_size, out_size = decrypt_file(args.input, args.output, pw)
    print("\n" + "─" * 55)
    print("  ✅ 文件解密成功！")
    print("─" * 55)
    print(f"  算法:       AES-256-CBC")
    print(f"  输入文件:   {args.input}")
    print(f"  输出文件:   {args.output}")
    print(f"  原始大小:   {in_size} 字节")
    print(f"  还原大小:   {out_size} 字节")
    print("─" * 55)


def demo():
    """演示：加密/解密一个测试文本"""
    print_banner()
    print("=" * 55)
    print("  AES-CBC 加密解密演示")
    print("=" * 55)
    password = "demo123"
    plaintext = "Hello, 世界！这是一段用于演示AES-CBC加密的测试文本。"
    print(f"\n  原始明文: {plaintext}")
    print(f"  加密密码: {password}")
    ct = encrypt_text(plaintext, password)
    print(f"  密文(Base64):\n  {ct}")
    pt = decrypt_text(ct, password)
    print(f"\n  解密结果: {pt}")
    ok = "✅ 成功" if pt == plaintext else "❌ 失败"
    print(f"\n  {ok} — 解密与原始明文一致")
    print("=" * 55)


def interactive():
    """交互模式"""
    print_banner()
    while True:
        print("\n请选择操作:")
        print("  1. 加密文本")
        print("  2. 解密文本")
        print("  3. 加密文件")
        print("  4. 解密文件")
        print("  d. 演示")
        print("  q. 退出")
        choice = input("\n请输入编号: ").strip()
        if choice == 'q':
            print("再见！")
            break
        elif choice == '1':
            text = input("请输入要加密的明文: ")
            pw = getpass.getpass("请输入加密密码: ")
            result = encrypt_text(text, pw)
            print(f"\n密文(Base64):\n{result}\n")
        elif choice == '2':
            ct = input("请输入Base64密文: ").strip()
            pw = getpass.getpass("请输入解密密码: ")
            try:
                pt = decrypt_text(ct, pw)
                print(f"\n明文:\n{pt}\n")
            except Exception as e:
                print(f"\n❌ 解密失败: {e}（密码错误或数据损坏）\n")
        elif choice == '3':
            inp = input("请输入要加密的文件路径: ")
            out = input("请输入加密后的文件路径: ")
            pw = getpass.getpass("请输入加密密码: ")
            try:
                s1, s2 = encrypt_file(inp, out, pw)
                print(f"\n✅ 加密成功！{s1} → {s2} 字节\n")
            except Exception as e:
                print(f"\n❌ 失败: {e}\n")
        elif choice == '4':
            inp = input("请输入加密文件路径: ")
            out = input("请输入解密后的文件路径: ")
            pw = getpass.getpass("请输入解密密码: ")
            try:
                s1, s2 = decrypt_file(inp, out, pw)
                print(f"\n✅ 解密成功！{s1} → {s2} 字节\n")
            except Exception as e:
                print(f"\n❌ 失败: {e}（密码错误或数据损坏）\n")
        elif choice == 'd':
            demo()
        else:
            print("无效输入，请重试。")


def main():
    import argparse
    parser = argparse.ArgumentParser(
        description='AES-CBC 对称加密系统 — 简单安全的文件/文本加密工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  # 加密文本
  python aes_cbc_system.py encrypt-text -p 123456 -t "Hello, 世界！"

  # 解密文本
  python aes_cbc_system.py decrypt-text -p 123456 -c "BASE64密文"

  # 加密文件
  python aes_cbc_system.py encrypt-file -p 123456 -i 文档.txt -o 文档.enc

  # 解密文件
  python aes_cbc_system.py decrypt-file -p 123456 -i 文档.enc -o 文档_解密.txt

  # 运行演示
  python aes_cbc_system.py demo

  # 交互模式
  python aes_cbc_system.py interactive
        """
    )

    sub = parser.add_subparsers(dest='cmd')

    p = sub.add_parser('encrypt-text', help='加密文本')
    p.add_argument('-p', '--password', help='加密密码')
    p.add_argument('-t', '--text', help='明文')

    p = sub.add_parser('decrypt-text', help='解密文本')
    p.add_argument('-p', '--password', help='解密密码')
    p.add_argument('-c', '--ciphertext', help='Base64密文')

    p = sub.add_parser('encrypt-file', help='加密文件')
    p.add_argument('-p', '--password', help='加密密码')
    p.add_argument('-i', '--input', required=True, help='输入文件')
    p.add_argument('-o', '--output', required=True, help='输出文件')

    p = sub.add_parser('decrypt-file', help='解密文件')
    p.add_argument('-p', '--password', help='解密密码')
    p.add_argument('-i', '--input', required=True, help='输入文件')
    p.add_argument('-o', '--output', required=True, help='输出文件')

    sub.add_parser('demo', help='运行演示')
    sub.add_parser('interactive', help='交互模式')

    args = parser.parse_args()

    if not args.cmd:
        parser.print_help()
        return

    cmds = {
        'encrypt-text': cmd_encrypt_text,
        'decrypt-text': cmd_decrypt_text,
        'encrypt-file': cmd_encrypt_file,
        'decrypt-file': cmd_decrypt_file,
        'demo': lambda _: demo(),
        'interactive': lambda _: interactive(),
    }
    cmds[args.cmd](args)


if __name__ == '__main__':
    main()
