"""Assemble the qualification input from two pinned files. Apache-2.0, CertHead project."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import json,sys,zipfile

def checked(data,digest):
    if sha256(data).hexdigest()!=digest:
        raise ValueError("Different file. Expected SHA-256 "+digest)
    return data

base=Path(sys.argv[1]) if len(sys.argv)>1 else Path("../12.36/CertHead-Research-12.36.zip")
out=Path("CertHead-Research-12.37.zip")
with zipfile.ZipFile(BytesIO(checked(base.read_bytes(),"0c6272ef63defa8bd4078d2a628cc9012be1e137f9a9742b9d7fc5fd11bddef5"))) as previous, \
     zipfile.ZipFile(BytesIO(checked(Path("changes.zip").read_bytes(),"7440c4e6384e909cf9f825f551547b567e79bb63978bf557e8812e3ec42ffb17"))) as changes:
    sources={"":changes.read("changes.bin")}
    buffer=bytearray()
    for member,start,length in json.loads(changes.read("recipe.json")):
        if member not in sources:sources[member]=previous.read(member)
        buffer.extend(sources[member][start:start+length])
    checked(buffer,"15ff853f827f06f5de34434fe0fd83004d9ba2f9528db85e4d29a2de098252de")
with out.open("xb") as file:file.write(buffer)
print(sha256(buffer).hexdigest(),out.name)
