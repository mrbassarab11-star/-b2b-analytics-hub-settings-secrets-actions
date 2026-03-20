#!/bin/bash
# B2B Analytics Hub - Git Initialization Script for macOS/Linux

set -e

echo "========================================"
echo "B2B Analytics Hub - Git Setup"
echo "========================================"
echo ""

# Check if git is installed
if ! command -v git &> /dev/null; then
    echo "ERROR: Git is not installed!"
    echo "macOS: brew install git"
    echo "Ubuntu/Debian: sudo apt install git"
    exit 1
fi

echo "[1/7] Configuring Git..."
git config --global user.name "Developer"
git config --global user.email "dev@example.com"
echo "[DONE]"
echo ""

echo "[2/7] Initializing local repository..."
git init
echo "[DONE]"
echo ""

echo "[3/7] Adding all files..."
git add .
echo "[DONE]"
echo ""

echo "[4/7] Creating initial commit..."
git commit -m "Initial commit: B2B Analytics Hub" -m "" -m "- Flask backend with PostgreSQL" -m "- Interactive dashboard with Plotly charts" -m "- AI interpretation via OpenRouter LLM" -m "- Docker & Docker Compose support" -m "- GitHub Actions CI/CD pipeline" -m "" -m "Assisted-By: Gordon"
echo "[DONE]"
echo ""

echo "[5/7] Renaming branch to 'main'..."
git branch -M main
echo "[DONE]"
echo ""

echo "[6/7] Git status:"
echo ""
git status
echo ""

echo "[7/7] Next steps:"
echo "========================================"
echo "1. Create repository on GitHub:"
echo "   - Go to https://github.com/new"
echo "   - Name: b2b-analytics-hub"
echo "   - Visibility: Private"
echo "   - DON'T initialize with README"
echo ""
echo "2. Add remote and push:"
echo "   git remote add origin https://github.com/YOUR_USERNAME/b2b-analytics-hub.git"
echo "   git push -u origin main"
echo ""
echo "3. Add Docker Hub secrets to GitHub:"
echo "   - Go to https://github.com/YOUR_USERNAME/b2b-analytics-hub/settings/secrets/actions"
echo "   - Add DOCKER_USERNAME secret"
echo "   - Add DOCKER_PASSWORD secret (use Docker Hub Personal Access Token)"
echo ""
echo "4. Check GitHub Actions:"
echo "   - Go to https://github.com/YOUR_USERNAME/b2b-analytics-hub/actions"
echo "   - Wait for workflow to complete"
echo "   - Image will be pushed to Docker Hub"
echo ""
echo "========================================"
