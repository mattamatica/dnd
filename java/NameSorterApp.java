import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.stream.Collectors;

// --- DOMAIN MODEL ---
class PersonName implements Comparable<PersonName> {
    private final String lastName;
    private final List<String> givenNames;
    private final String fullName;

    public PersonName(String fullName) {
        if (fullName == null || fullName.trim().isEmpty()) {
            throw new IllegalArgumentException("Name cannot be empty");
        }
        String[] parts = fullName.trim().split("\\s+");
        if (parts.length < 2 || parts.length > 4) {
            throw new IllegalArgumentException("Invalid name format: " + fullName);
        }

        this.fullName = fullName.trim();
        this.lastName = parts[parts.length - 1];
        this.givenNames = Arrays.asList(Arrays.copyOfRange(parts, 0, parts.length - 1));
    }

    public String getFullName() {
        return fullName;
    }

    @Override
    public int compareTo(PersonName other) {
        int lastCompare = this.lastName.compareToIgnoreCase(other.lastName);
        if (lastCompare != 0) {
            return lastCompare;
        }

        // Compare given names sequentially
        int minSize = Math.min(this.givenNames.size(), other.givenNames.size());
        for (int i = 0; i < minSize; i++) {
            int givenCompare = this.givenNames.get(i).compareToIgnoreCase(other.givenNames.get(i));
            if (givenCompare != 0) {
                return givenCompare;
            }
        }
        return Integer.compare(this.givenNames.size(), other.givenNames.size());
    }
}

// --- INTERFACES (DIP) ---
interface NameReader {
    List<String> readNames() throws IOException;
}

interface NameWriter {
    void write(List<PersonName> names) throws IOException;
}

// --- IMPLEMENTATIONS ---
class FileNameReader implements NameReader {
    private final Path filePath;

    public FileNameReader(String filePath) {
        this.filePath = Paths.get(filePath);
    }

    @Override
    public List<String> readNames() throws IOException {
        if (!Files.exists(filePath)) {
            throw new FileNotFoundException("File not found: " + filePath);
        }
        return Files.readAllLines(filePath).stream()
                .map(String::trim)
                .filter(line -> !line.isEmpty())
                .collect(Collectors.toList());
    }
}

class NameSorter {
    public List<PersonName> sort(List<PersonName> names) {
        List<PersonName> sorted = new ArrayList<>(names);
        Collections.sort(sorted);
        return sorted;
    }
}

class ConsoleNameWriter implements NameWriter {
    @Override
    public void write(List<PersonName> names) {
        for (PersonName person : names) {
            System.out.println(person.getFullName());
        }
    }
}

class FileNameWriter implements NameWriter {
    private final Path filePath;

    public FileNameWriter(String filePath) {
        this.filePath = Paths.get(filePath);
    }

    @Override
    public void write(List<PersonName> names) throws IOException {
        List<String> lines = names.stream()
                .map(PersonName::getFullName)
                .collect(Collectors.toList());
        Files.write(filePath, lines);
    }
}

class CompositeNameWriter implements NameWriter {
    private final List<NameWriter> writers;

    public CompositeNameWriter(List<NameWriter> writers) {
        this.writers = writers;
    }

    @Override
    public void write(List<PersonName> names) throws IOException {
        for (NameWriter writer : writers) {
            writer.write(names);
        }
    }
}

// --- ORCHESTRATOR ---
public class NameSorterApp {
    private final NameReader reader;
    private final NameSorter sorter;
    private final NameWriter writer;

    public NameSorterApp(NameReader reader, NameSorter sorter, NameWriter writer) {
        this.reader = reader;
        this.sorter = sorter;
        this.writer = writer;
    }

    public void run() {
        try {
            List<String> rawNames = reader.readNames();
            List<PersonName> people = new ArrayList<>();
            List<String> skippedNames = new ArrayList<>();

            for (String name : rawNames) {
                try {
                    people.add(new PersonName(name));
                } catch (Exception e) {
                    skippedNames.add(name);
                }
            }

            List<PersonName> sortedPeople = sorter.sort(people);
            writer.write(sortedPeople);

            // Print skipped names to stderr at the end
            if (!skippedNames.isEmpty()) {
                System.err.println("\n--- Non-Compliant Names Skipped ---");
                for (String skipped : skippedNames) {
                    System.err.println(skipped);
                }
            }

        } catch (IOException e) {
            System.err.println("An error occurred: " + e.getMessage());
        }
    }

    public static void main(String[] args) {
        if (args.length < 1) {
            System.out.println("Usage: java NameSorterApp <file-path>");
            System.exit(1);
        }

        String inputFile = args[0];
        NameReader reader = new FileNameReader(inputFile);
        NameSorter sorter = new NameSorter();
        NameWriter writer = new CompositeNameWriter(Arrays.asList(
                new ConsoleNameWriter(),
                new FileNameWriter("sorted-names-list.txt")));

        NameSorterApp app = new NameSorterApp(reader, sorter, writer);
        app.run();
    }
}