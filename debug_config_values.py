#!/usr/bin/env python3
"""
Debug configuration values to check if WordPress credentials are being read correctly
"""
import os

print("Environment variables:")
print(f"WP_USERNAME: {repr(os.getenv('WP_USERNAME'))}")
print(f"WP_APP_PASSWORD: {repr(os.getenv('WP_APP_PASSWORD'))}")

print("\nConfig class test:")
try:
    from config import Config
    c = Config()
    print(f"config.wp_username: {repr(c.wp_username)}")
    print(f"config.wp_password: {repr(c.wp_password)}")
    print(f"bool(wp_username): {bool(c.wp_username)}")
    print(f"bool(wp_password): {bool(c.wp_password)}")
except Exception as e:
    print(f"Config error: {e}")