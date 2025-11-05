import sys
import os
import zlib


def main():
    # You can use print statements as follows for debugging, they'll be visible when running tests.
    print("Logs from your program will appear here!", file=sys.stderr)

    
    command = sys.argv[1]


    def blob(file_path):
        with open(file_path, "rb") as f:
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
            return sha1_name
    
    def write_tree():
        entries = []
        dir = os.getcwd()
        for item in os.listdir(dir):
            file_path = os.path.join(dir, item)
            if item == ".git":
                continue
            if os.path.isfile(file_path):
                sha1_name = blob(file_path)
                entries.append(f"100644 {item}\0".encode('utf-8') + bytes.fromhex(sha1_name))
            elif os.path.isdir(file_path):
                os.chdir(file_path)
                tree_sha1 = write_tree()
                os.chdir(dir)
                if tree_sha1:  # Only append if we got a valid hash
                    entries.append(f"40000 {item}\0".encode('utf-8') + bytes.fromhex(tree_sha1))

        if not entries:  # If directory is empty, return None
            return None

        # Sort entries to match Git's behavior
        entries.sort()
        
        tree_content = b"".join(entries)
        header = f"tree {len(tree_content)}\0".encode('utf-8')
        store = header + tree_content
        os_sha1 = zlib.compress(store)
        
        import hashlib
        sha1_name = hashlib.sha1(store).hexdigest()
        dir_name = sha1_name[:2]
        file_name = sha1_name[2:]
        
        os.makedirs(os.path.join(".git", "objects", dir_name), exist_ok=True)
        with open(os.path.join(".git", "objects", dir_name, file_name), "wb") as obj_file:
            obj_file.write(os_sha1)
        
        return sha1_name

        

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
        with open(f".git/objects/{sys.argv[3][:2]}/{sys.argv[3][2:]}", "rb") as f:
            data = zlib.decompress(f.read())
            _, tree_data = data.split(b"\x00", maxsplit=1)
            while tree_data:
                mode, tree_data = tree_data.split(b"\x00", maxsplit=1)
                _, name = mode.split()
                print(name.decode("utf-8"))
                tree_data = tree_data[20:]
    elif command == 'write-tree':
        write_tree()
        sys.stdout.write(write_tree())
    elif command == "commit-tree":
        # parse args: ./your_program.sh commit-tree <tree_sha> -p <commit_sha> -m <message>
        tree_sha1 = sys.argv[2] if len(sys.argv) > 2 else None
        parent_sha1 = None
        message = ""
        i = 3
        while i < len(sys.argv):
            if sys.argv[i] == "-p" and i + 1 < len(sys.argv):
                parent_sha1 = sys.argv[i + 1]
                i += 2
            elif sys.argv[i] == "-m" and i + 1 < len(sys.argv):
                message = sys.argv[i + 1]
                i += 2
            else:
                i += 1

        author = "Your Name <your@gmail.com>"
        import time, hashlib
        timestamp = int(time.time())

        parts = [f"tree {tree_sha1}"]
        if parent_sha1:
            parts.append(f"parent {parent_sha1}")
        parts.append(f"author {author} {timestamp} +0000")
        parts.append(f"committer {author} {timestamp} +0000")
        commit_content = "\n".join(parts) + "\n\n" + message + "\n"

        header = f"commit {len(commit_content)}\0".encode("utf-8")
        store = header + commit_content.encode("utf-8")
        compressed = zlib.compress(store)
        sha1_name = hashlib.sha1(store).hexdigest()

        dir_name = sha1_name[:2]
        file_name = sha1_name[2:]
        os.makedirs(os.path.join(".git", "objects", dir_name), exist_ok=True)
        with open(os.path.join(".git", "objects", dir_name, file_name), "wb") as obj_file:
            obj_file.write(compressed)

        # print only the 40-char SHA as required
        sys.stdout.write(sha1_name)
    else:
        raise RuntimeError(f"Unknown command #{command}")


if __name__ == "__main__":
    main()
