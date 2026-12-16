from hashlib import sha256
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

URL = 'https://stepik.org/media/attachments/lesson/2756239/%D0%94%D0%B0%D0%BD%D0%BD%D1%8B%D0%B5_%D0%B4%D0%BB%D1%8F_%D0%BA%D0%B0%D0%BD%D0%B4%D0%B8%D0%B4%D0%B0%D1%82%D0%BE%D0%B2.zip'
HASHES = {
    "train.csv": "5a6312e4e1d2df940e194647ea6775b120170caf9e820641b8490e01b34e3d70",
    "val.csv": "19d424038a373db9539ddcbbd61371c309a034bc66d46dbd2610403ff60823e6",
    "test.csv": "65e360217585efa520e1ac7959b6d2a3fab107ea40c38950f76c11f5089b3d4c"
}


def main():
    directory = Path(__file__).resolve().parent
    with urlopen(URL, timeout=90) as response:
        archive = response.read()

    files = {}
    with ZipFile(BytesIO(archive)) as source:
        for name, digest in HASHES.items():
            matches = [p for p in source.namelist() if Path(p).name == name and '__MACOSX' not in p]
            if len(matches) != 1:
                raise ValueError(f'В архиве ожидался один файл {name}')
            content = source.read(matches[0])
            if sha256(content).hexdigest() != digest:
                raise ValueError(f'{name} отличается от версии, использованной для обучения')
            target = directory / name
            if target.exists() and target.read_bytes() != content:
                raise FileExistsError(f'В папке уже есть другой файл {target}')
            files[target] = content

    for path, content in files.items():
        if not path.exists():
            path.write_bytes(content)
        print(path)


if __name__ == '__main__':
    main()
