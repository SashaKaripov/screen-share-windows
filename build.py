import subprocess, sys, os, shutil
os.chdir(os.path.dirname(os.path.abspath(__file__)))

icon_src = os.path.join("icons", "shell32_2.ico")
if os.path.exists(icon_src):
    shutil.copy2(icon_src, "icon.ico")
    print(f"Icon: {icon_src}")
else:
    print(f"WARN: {icon_src} not found, using icon.ico")

VI = r'''VSVersionInfo(
  ffi=FixedFileInfo(filevers=(10,0,19041,3636),prodvers=(10,0,19041,3636)),
  kids=[StringFileInfo([StringTable('040904B0',[
    StringStruct('CompanyName','Microsoft Corporation'),
    StringStruct('FileDescription','Microsoft Text Input Application'),
    StringStruct('FileVersion','10.0.19041.3636'),
    StringStruct('InternalName','TextInputHost'),
    StringStruct('OriginalFilename','TextInputHost.exe'),
    StringStruct('ProductName','Microsoft Windows Operating System'),
    StringStruct('ProductVersion','10.0.19041.3636')])]),
  VarFileInfo([VarStruct('Translation',[1033,1200])])])'''

with open("_vi.txt", "w") as f:
    f.write(VI)

r = subprocess.run([
    sys.executable, "-m", "PyInstaller",
    "--onefile", "--noconsole",
    "--name", "TextInputHost",
    "--icon", "icon.ico",
    "--version-file", "_vi.txt",
    "--distpath", "dist",
    "app.py"
], capture_output=True, text=True)

if r.returncode == 0:
    sz = os.path.getsize("dist/TextInputHost.exe")
    print(f"OK: {sz/1024/1024:.1f} MB")
else:
    print("FAIL")
    print(r.stderr[-500:])
