#!/bin/bash

# Test script to verify package can be built and installed locally

echo "🔧 Cleaning previous builds..."
rm -rf dist/ build/ *.egg-info

echo ""
echo "🐍 Activating virtual environment..."
source .venv/bin/activate

echo ""
echo "📦 Installing build tools..."
pip install --quiet build wheel setuptools --upgrade

echo ""
echo "📦 Building package..."
python -m build

if [ $? -ne 0 ]; then
    echo "❌ Build failed!"
    deactivate
    exit 1
fi

echo ""
echo "✅ Build successful!"
echo ""
echo "📋 Generated files:"
ls -lh dist/

echo ""
echo "✅ Package is ready to publish!"
echo ""
echo "📝 Next steps:"
echo "1. Update author info in setup.py and pyproject.toml"
echo "2. Update LICENSE with your name"  
echo "3. Create a GitHub repository"
echo "4. Follow PUBLISHING.md to publish to PyPI"
echo ""
echo "To test installation locally:"
echo "  pip install -e ."
echo ""
echo "To publish to PyPI:"
echo "  pip install twine"
echo "  python -m twine upload dist/*"

deactivate

