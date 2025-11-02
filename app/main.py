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
    else:
        raise RuntimeError(f"Unknown command #{command}")


if __name__ == "__main__":
    main()
