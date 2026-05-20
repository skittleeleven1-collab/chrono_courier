# Build script: installs deps and produces a single-file exe for the client
python -m pip install -r requirements.txt
# Build a one-file exe for the client
pyinstaller --onefile --name ChronoCourierClient src/client.py
Write-Output "Build complete. See dist\ChronoCourierClient.exe"