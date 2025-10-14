    public void tryCatcher() {
        try {
            boolean b = false;
            String v = getVersion();
        } catch (Exception e) {
            System.out.println("An error occurred: " + e.getMessage());
        }
    }