"""Setup script to store Lakebase URL as a Databricks secret.

Run this once from a Databricks notebook:
    %sh python setup_secrets.py
"""
import os
import sys
import base64
import subprocess


def setup_lakebase_secret():
    """Store Lakebase connection URL as a secret."""
    print("=" * 60)
    print("Lakebase Secret Setup")
    print("=" * 60)
    
    # Get Lakebase URL from user
    print("\nEnter your Lakebase Postgres connection URL:")
    print("Format: postgresql://user:password@host:port/database")
    print("Example: postgresql://myuser:mypass@instance-xxx.cloud.databricks.com:5432/mydb")
    print()
    
    lakebase_url = input("Lakebase URL: ").strip()
    
    if not lakebase_url:
        print("Error: URL cannot be empty")
        return False
    
    if not lakebase_url.startswith('postgresql://'):
        print("Warning: URL should start with 'postgresql://'")
        confirm = input("Continue anyway? (y/n): ").strip().lower()
        if confirm != 'y':
            return False
    
    # Base64 encode the URL
    encoded_url = base64.b64encode(lakebase_url.encode('utf-8')).decode('utf-8')
    
    # Store in Databricks secrets
    scope = 'database'
    key = 'lakebase-url'
    
    print(f"\nStoring secret in scope '{scope}' with key '{key}'...")
    
    try:
        # Use databricks CLI to store the secret
        cmd = [
            'databricks', 'secrets', 'put-secret',
            scope, key,
            '--string-value', encoded_url
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("\n✓ Secret stored successfully!")
            print(f"  Scope: {scope}")
            print(f"  Key: {key}")
            print("\nYou can now deploy the app.")
            return True
        else:
            print(f"\n✗ Error storing secret: {result.stderr}")
            print("\nMake sure:")
            print("  1. The 'database' secret scope exists")
            print("  2. You have permission to write secrets")
            print("  3. Databricks CLI is configured")
            return False
            
    except FileNotFoundError:
        print("\n✗ Error: databricks CLI not found")
        print("Install it with: pip install databricks-cli")
        print("Then configure: databricks configure --token")
        return False
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        return False


if __name__ == '__main__':
    print("\nNote: This script should be run from a Databricks notebook:")
    print("  %sh python setup_secrets.py")
    print()
    
    success = setup_lakebase_secret()
    sys.exit(0 if success else 1)