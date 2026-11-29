from exchangepulse.cli import main
if __name__ == "__main__":
    import sys
    sys.argv = [sys.argv[0], "validate", *sys.argv[1:]]
    main()
