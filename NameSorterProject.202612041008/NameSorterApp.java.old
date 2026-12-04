import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.text.Collator;
import java.util.*;
import java.util.stream.Collectors;

// ==========================================
// DOMAIN MODEL
// ==========================================

class PersonName implements Comparable<PersonName> {

    private final String lastName;
    private final List<String> givenNames;
    private final String fullName;

    public PersonName(String fullName) {

        if (fullName == null || fullName.trim().isEmpty()) {
            throw new IllegalArgumentException(
                "Name cannot be empty"
            );
        }

        this.fullName = fullName.trim();

        String[] parts = this.fullName.split("\\s+");

        if (parts.length < 2 || parts.length > 4) {
            throw new IllegalArgumentException(
                "Expected 1-3 given names and a surname"
            );
        }

        this.lastName = parts[parts.length - 1];

        this.givenNames = Arrays.asList(
            Arrays.copyOfRange(parts, 0, parts.length - 1)
        );
    }

    public String getFullName() {
        return fullName;
    }

    public String getLastName() {
        return lastName;
    }

    public List<String> getGivenNames() {
        return givenNames;
    }

    @Override
    public int compareTo(PersonName other) {

        Collator collator = Collator.getInstance(Locale.ROOT);

        collator.setStrength(Collator.PRIMARY);

        // First: Sort by surname
        int result = collator.compare(
            this.lastName,
            other.lastName
        );

        if (result != 0) {
            return result;
        }

        // Second: Sort by given names
        int minSize = Math.min(
            this.givenNames.size(),
            other.givenNames.size()
        );

        for (int i = 0; i < minSize; i++) {

            result = collator.compare(
                this.givenNames.get(i),
                other.givenNames.get(i)
            );

            if (result != 0) {
                return result;
            }
        }

        result = Integer.compare(
            this.givenNames.size(),
            other.givenNames.size()
        );

        if (result != 0) {
            return result;
        }

        // Final deterministic comparison
        return this.fullName.compareToIgnoreCase(
            other.fullName
        );
    }
}

// ==========================================
// VALIDATION RESULT
// ==========================================

class InvalidName {

    private final int lineNumber;
    private final String name;
    private final String reason;

    public InvalidName(
        int lineNumber,
        String name,
        String reason
    ) {
        this.lineNumber = lineNumber;
        this.name = name;
        this.reason = reason;
    }

    public int getLineNumber() {
        return lineNumber;
    }

    public String getName() {
        return name;
    }

    public String getReason() {
        return reason;
    }
}

// ==========================================
// READER INTERFACE
// ==========================================

interface NameReader {
    List<String> readNames() throws IOException;
}

// ==========================================
// WRITER INTERFACE
// ==========================================

interface NameWriter {
    void write(List<PersonName> names) throws IOException;
}

// ==========================================
// FILE READER
// ==========================================

class FileNameReader implements NameReader {

    private final Path filePath;

    public FileNameReader(String filePath) {
        this.filePath = Paths.get(filePath)
            .toAbsolutePath()
            .normalize();
    }

    @Override
    public List<String> readNames() throws IOException {

        if (!Files.exists(filePath)) {
            throw new FileNotFoundException(
                "File not found: " + filePath
            );
        }

        if (!Files.isRegularFile(filePath)) {
            throw new IOException(
                "Input path is not a regular file: " + filePath
            );
        }

        return Files.readAllLines(
            filePath,
            StandardCharsets.UTF_8
        );
    }
}

// ==========================================
// NAME SORTER
// ==========================================

class NameSorter {

    public List<PersonName> sort(List<PersonName> names) {

        List<PersonName> sorted = new ArrayList<>(names);

        Collections.sort(sorted);

        return sorted;
    }
}

// ==========================================
// CONSOLE WRITER
// ==========================================

class ConsoleNameWriter implements NameWriter {

    @Override
    public void write(List<PersonName> names) {

        System.out.println("\n========== SORTED NAMES ==========\n");

        for (PersonName person : names) {
            System.out.println(person.getFullName());
        }

        System.out.println("\nTotal sorted names: " + names.size());
    }
}

// ==========================================
// FILE WRITER
// ==========================================

class FileNameWriter implements NameWriter {

    private final Path filePath;

    public FileNameWriter(String filePath) {

        this.filePath = Paths.get(filePath)
            .toAbsolutePath()
            .normalize();
    }

    @Override
    public void write(List<PersonName> names)
        throws IOException {

        List<String> lines = names.stream()
            .map(PersonName::getFullName)
            .collect(Collectors.toList());

        Files.write(
            filePath,
            lines,
            StandardCharsets.UTF_8,
            StandardOpenOption.CREATE,
            StandardOpenOption.TRUNCATE_EXISTING
        );

        System.out.println(
            "\nSorted names saved to: " + filePath
        );
    }
}

// ==========================================
// COMPOSITE WRITER
// ==========================================

class CompositeNameWriter implements NameWriter {

    private final List<NameWriter> writers;

    public CompositeNameWriter(List<NameWriter> writers) {

        this.writers = new ArrayList<>(writers);
    }

    @Override
    public void write(List<PersonName> names)
        throws IOException {

        for (NameWriter writer : writers) {
            writer.write(names);
        }
    }
}

// ==========================================
// ORCHESTRATOR
// ==========================================

public class NameSorterApp {

    private final NameReader reader;
    private final NameSorter sorter;
    private final NameWriter writer;

    private final Path inputPath;

    public NameSorterApp(
        NameReader reader,
        NameSorter sorter,
        NameWriter writer,
        Path inputPath
    ) {

        this.reader = reader;
        this.sorter = sorter;
        this.writer = writer;
        this.inputPath = inputPath.toAbsolutePath().normalize();
    }

    public void run() {

        try {

            // Step 1: Read names
            List<String> rawNames = reader.readNames();

            List<PersonName> validNames = new ArrayList<>();
            List<InvalidName> invalidNames = new ArrayList<>();

            // Step 2: Validate names
            for (int i = 0; i < rawNames.size(); i++) {

                String name = rawNames.get(i).trim();

                if (name.isEmpty()) {
                    continue;
                }

                try {

                    validNames.add(new PersonName(name));

                } catch (IllegalArgumentException e) {

                    invalidNames.add(
                        new InvalidName(
                            i + 1,
                            name,
                            e.getMessage()
                        )
                    );
                }
            }

            // Step 3: Sort names
            List<PersonName> sortedNames =
                sorter.sort(validNames);

            // Step 4: Write results
            writer.write(sortedNames);

            // Step 5: Report invalid names
            printInvalidNames(invalidNames);

            // Step 6: Summary
            System.out.println("\n========== SUMMARY ==========");
            System.out.println("Total input lines: " + rawNames.size());
            System.out.println("Valid names: " + validNames.size());
            System.out.println("Invalid names: " + invalidNames.size());

        } catch (IOException e) {

            System.err.println(
                "File error: " + e.getMessage()
            );
        }
    }

    private void printInvalidNames(
        List<InvalidName> invalidNames
    ) {

        if (invalidNames.isEmpty()) {
            return;
        }

        System.err.println(
            "\n========== INVALID NAMES ==========\n"
        );

        for (InvalidName invalid : invalidNames) {

            System.err.println(
                "Line " + invalid.getLineNumber()
                + ": " + invalid.getName()
                + " | " + invalid.getReason()
            );
        }
    }

    // ======================================
    // MAIN METHOD
    // ======================================

    public static void main(String[] args) {

        if (args.length < 1 || args.length > 2) {

            System.out.println(
                "Usage: java NameSorterApp <input-file> [output-file]"
            );

            System.exit(1);
        }

        String inputFile = args[0];

        String outputFile = args.length == 2
            ? args[1]
            : "sorted-names-list.txt";

        Path inputPath = Paths.get(inputFile)
            .toAbsolutePath()
            .normalize();

        Path outputPath = Paths.get(outputFile)
            .toAbsolutePath()
            .normalize();

        // Prevent accidental input overwrite
        if (inputPath.equals(outputPath)) {

            System.err.println(
                "Error: Input and output files must be different."
            );

            System.exit(1);
        }

        NameReader reader =
            new FileNameReader(inputFile);

        NameSorter sorter =
            new NameSorter();

        NameWriter writer =
            new CompositeNameWriter(
                Arrays.asList(
                    new ConsoleNameWriter(),
                    new FileNameWriter(outputFile)
                )
            );

        NameSorterApp app =
            new NameSorterApp(
                reader,
                sorter,
                writer,
                inputPath
            );

        app.run();
    }
}
