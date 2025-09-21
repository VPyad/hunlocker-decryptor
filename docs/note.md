To build script:
```sh
python3 -m venv venv
source venv/bin/activate && pip install -r requirements.txt
```

To build single executable file:
``` sh
pyinstaller --onefile decrypt.py
```

As a result will be created `dist` folder with `decrypt` executable file. Now this file can be copied where it needed.

Run `decrypt` file just like any exec file. To run from project root directory:
```sh
./dist/decrypt encrypted_token_here token_hash_here
```

pyinstaller will also creates `build` folder and `decrypt.spec` file. They do not needed to run `decrypt` exec.

If new version is developed, do not forget to create new release and upload binary in GitHub.