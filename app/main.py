import sys
import os
import zlib


def main():
    # You can use print statements as follows for debugging, they'll be visible when running tests.
    print("Logs from your program will appear here!", file=sys.stderr)

    
    command = sys.argv[1]

    if command == "init":
        os.mkdir(".git")
        os.mkdir(".git/objects")
        os.mkdir(".git/refs")
        with open(".git/HEAD", "w") as f:
            f.write("ref: refs/heads/main\n")
        print("Initialized git directory")
    elif sys.argv[1] == "cat-file":
        os.chdir(".git/objects")
        file_dir = sys.argv[3][:2]
        file_name = sys.argv[3][2:]
        os.chdir(file_dir)
        with open(file_name, "rb") as f:
            content = f.read()
            content = zlib.decompress(content).decode('utf-8')
            content = content.split('\0')[1].split('\n', 1)[0]
            sys.stdout.write(content)
    elif command == "hash-object":
        with open(sys.argv[3], "rb") as f:
            content = f.read()
            header = f"blob {len(content)}\0".encode('utf-8')
            store = header + content
            sha1 = zlib.compress(store)
            import hashlib
            sha1_name = hashlib.sha1(store).hexdigest()
            dir_name = sha1_name[:2]
            file_name = sha1_name[2:]
            os.makedirs(os.path.join(".git", "objects", dir_name), exist_ok=True)
            with open(os.path.join(".git", "objects", dir_name, file_name), "wb") as obj_file:
                obj_file.write(sha1)
            sys.stdout.write(sha1_name) 
    elif command == 'ls-tree':
        with open('.git/objects/' + sys.argv[3][:2] + '/' + sys.argv[3][2:], 'rb') as f:
            content = f.read()
            content = zlib.decompress(content)
            content = content.split(b'\x00',maxsplit=1)[1]
            lines = content.split(b'\x00',maxsplit=1)
            i = -1
            for line in lines:
                i = i + 1
                parts = line[i].split().decode('utf-8')
                name = parts[3]   
        pass
    else:
        raise RuntimeError(f"Unknown command #{command}")


if __name__ == "__main__":
    main()
