# Publishing Guide

This guide explains how to publish your package to PyPI so others can install it with `pip install supabase-user-delete-tui`.

## Prerequisites

1. **Create accounts:**
   - PyPI: https://pypi.org/account/register/
   - TestPyPI (for testing): https://test.pypi.org/account/register/

2. **Install build tools:**
   ```bash
   pip install --upgrade pip setuptools wheel twine build
   ```

## Before Publishing

1. **Update package metadata** in `setup.py` and `pyproject.toml`:
   - Replace `Your Name` with your actual name
   - Replace `your.email@example.com` with your email
   - Update the GitHub URL with your actual repository
   - Update version number (follow semantic versioning)

2. **Add your name to LICENSE file**

3. **Verify everything works locally:**
   ```bash
   # Install in development mode
   pip install -e .
   
   # Test the command
   supabase-user-delete
   ```

## Build the Package

```bash
# Clean previous builds
rm -rf dist/ build/ *.egg-info

# Build the package
python -m build
```

This creates two files in the `dist/` directory:
- `.tar.gz` - source distribution
- `.whl` - wheel distribution

## Test on TestPyPI First

1. **Upload to TestPyPI:**
   ```bash
   python -m twine upload --repository testpypi dist/*
   ```
   
   Enter your TestPyPI username and password when prompted.

2. **Test installation from TestPyPI:**
   ```bash
   # Create a fresh virtual environment
   python -m venv test-env
   source test-env/bin/activate  # On Windows: test-env\Scripts\activate
   
   # Install from TestPyPI
   pip install --index-url https://test.pypi.org/simple/ --extra-index-url https://pypi.org/simple/ supabase-user-delete-tui
   
   # Test it works
   supabase-user-delete
   
   # Clean up
   deactivate
   rm -rf test-env
   ```

## Publish to PyPI

Once you've verified everything works on TestPyPI:

```bash
python -m twine upload dist/*
```

Enter your PyPI username and password when prompted.

## Using API Tokens (Recommended)

Instead of passwords, use API tokens for better security:

1. **Create API tokens:**
   - PyPI: https://pypi.org/manage/account/token/
   - TestPyPI: https://test.pypi.org/manage/account/token/

2. **Configure `.pypirc` file:**
   ```bash
   # Create/edit ~/.pypirc
   cat > ~/.pypirc << 'EOF'
   [distutils]
   index-servers =
       pypi
       testpypi

   [pypi]
   username = __token__
   password = pypi-your-api-token-here

   [testpypi]
   username = __token__
   password = pypi-your-testpypi-token-here
   EOF

   # Secure the file
   chmod 600 ~/.pypirc
   ```

3. **Now you can upload without entering credentials:**
   ```bash
   python -m twine upload --repository testpypi dist/*
   python -m twine upload dist/*
   ```

## Versioning

Follow semantic versioning (MAJOR.MINOR.PATCH):

- **MAJOR** - incompatible API changes
- **MINOR** - add functionality (backwards compatible)
- **PATCH** - bug fixes (backwards compatible)

Update version in both `setup.py` and `pyproject.toml` before each release.

## Publishing Updates

1. Make your changes
2. Update version number in `setup.py` and `pyproject.toml`
3. Update CHANGELOG (if you have one)
4. Rebuild and upload:
   ```bash
   rm -rf dist/ build/ *.egg-info
   python -m build
   python -m twine upload dist/*
   ```

## Automation with GitHub Actions (Optional)

You can automate releases using GitHub Actions. Create `.github/workflows/publish.yml`:

```yaml
name: Publish to PyPI

on:
  release:
    types: [published]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.x'
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install build twine
    - name: Build package
      run: python -m build
    - name: Publish to PyPI
      env:
        TWINE_USERNAME: __token__
        TWINE_PASSWORD: ${{ secrets.PYPI_API_TOKEN }}
      run: twine upload dist/*
```

Add your PyPI API token as a secret named `PYPI_API_TOKEN` in your GitHub repository settings.

## Checklist Before Publishing

- [ ] All tests pass
- [ ] README is complete and accurate
- [ ] Version number updated
- [ ] Author name and email updated
- [ ] LICENSE file updated with your name
- [ ] GitHub repository URL is correct
- [ ] Tested on TestPyPI
- [ ] Dependencies are correctly specified
- [ ] Command-line entry point works

## After Publishing

1. **Verify installation:**
   ```bash
   pip install supabase-user-delete-tui
   supabase-user-delete --help
   ```

2. **Check the PyPI page:**
   https://pypi.org/project/supabase-user-delete-tui/

3. **Update your README with installation instructions** (already done!)

## Troubleshooting

**"Package already exists" error:**
- You cannot overwrite an existing version
- Increment the version number and rebuild

**Import errors after installation:**
- Check that `packages=find_packages()` in setup.py is correct
- Verify package structure has `__init__.py` files

**Command not found after installation:**
- Check `entry_points` in setup.py
- Try `python -m src.app` as alternative
- Reinstall with `pip install --force-reinstall`

**Missing dependencies:**
- Ensure `install_requires` in setup.py is complete
- Test in a clean virtual environment
