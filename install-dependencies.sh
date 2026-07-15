#!/bin/bash

# Install system dependencies
# This script follows GitHub Actions standards for dependency installation

set -e

# Detect OS
if [ -f /etc/os-release ]; then
    . /etc/os-release
    OS=$ID
elif [ -f /etc/debian_version ]; then
    OS=debian
elif [ -f /etc/redhat-release ]; then
    OS=rhel
else
    echo "Unsupported OS"
    exit 1
fi

# Install dependencies based on OS
case $OS in
    ubuntu|debian)
        echo "Installing dependencies on Ubuntu/Debian..."
        sudo apt-get update
        sudo apt-get install -y libvips libvips-dev
        ;;
    centos|rhel|fedora)
        echo "Installing dependencies on CentOS/RHEL/Fedora..."
        sudo yum install -y vips vips-devel
        ;;
    darwin)
        echo "Installing dependencies on macOS..."
        if command -v brew &> /dev/null; then
            brew install vips
        else
            echo "Homebrew not found. Please install Homebrew first."
            exit 1
        fi
        ;;
    *)
        echo "Unsupported OS: $OS"
        exit 1
        ;;
esac

echo "Dependencies installed successfully!"
