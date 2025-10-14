package com.example.test;

import java.util.*;
import java.io.IOException;

/**
 * Main class for testing Java parsing
 */
public class Sample {

    // Class fields
    private static final String VERSION = "1.0";
    private String name;
    protected int value;

    // Static block
    static {
        System.out.println("Static initializer");
    }

    // Constructors
    public Sample() {
        this("default", 0);
    }

    public Sample(String name) {
        this(name, 0);
    }

    public Sample(String name, int value) {
        this.name = name;
        this.value = value;
    }

    // Regular methods
    public String getName() {
        return name;
    }

    public void setName(String name) {
        this.name = name;
    }

    // Static method
    public static String getVersion() {
        return VERSION;
    }

    // Method with throws
    public void riskyOperation() throws IOException {
        if (value < 0) {
            throw new IOException("Invalid value");
        }
    }

    // Try-Catcher
    public void tryCatcher() {
        try {
            boolean b = false;
            String v = getVersion();
        } catch (Exception e) {
            System.out.println("An error occurred: " + e.getMessage());
        }
    }

    // Overloaded methods
    public int calculate(int x) {
        return x * 2;
    }

    public int calculate(int x, int y) {
        return x + y;
    }

    public double calculate(double x) {
        return x * 3.14;
    }

    // Private method
    private void privateHelper() {
        System.out.println("Private helper");
    }

    // Inner class
    public class InnerClass {
        private String innerField;

        public void innerMethod() {
            System.out.println("Inner method");
        }
    }

    // Static nested class
    public static class StaticNested {
        public static void nestedStaticMethod() {
            System.out.println("Static nested");
        }
    }

    // Interface inside class
    public interface InnerInterface {
        void doSomething();
    }
}

// Another top-level class in the same file
class HelperClass {
    public void help() {
        System.out.println("Helper");
    }
}