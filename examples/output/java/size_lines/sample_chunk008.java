    public void riskyOperation() throws IOException {
        if (value < 0) {
            throw new IOException("Invalid value");
        }
    }

    // Try-Catcher