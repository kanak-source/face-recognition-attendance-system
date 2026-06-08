import java.util.*;
import java.io.*;

public class Chatbot {

    static HashMap<Integer, Boolean> attendance = new HashMap<>();
    static final String FILE_NAME = "attendance.txt";

    public static void main(String[] args) {

        loadAttendance(); // load data from file

        Scanner sc = new Scanner(System.in);
        String input;

        System.out.println("=== Smart Attendance Chatbot ===");
        System.out.println("Type 'exit' to stop");

        while (true) {
            System.out.print("\nYou: ");
            input = sc.nextLine().toLowerCase();

            if (input.equals("exit")) {
                saveAttendance(); // save before exit
                System.out.println("Bot: Data saved. Goodbye!");
                break;
            }

            else if (input.contains("mark")) {
                System.out.print("Bot: Enter your Student ID: ");
                int id = sc.nextInt();
                sc.nextLine();

                attendance.put(id, true);
                System.out.println("Bot: Attendance marked for ID " + id);
            }

            else if (input.contains("show")) {
                System.out.println("Bot: Attendance Records:");
                for (Integer id : attendance.keySet()) {
                    System.out.println("Student ID: " + id + " -> Present");
                }
            }

            else if (input.contains("hello")) {
                System.out.println("Bot: Hello! Welcome!");
            }

            else {
                System.out.println("Bot: Sorry, I didn't understand.");
            }
        }

        sc.close();
    }

    // Save attendance to file
    public static void saveAttendance() {
        try {
            BufferedWriter bw = new BufferedWriter(new FileWriter(FILE_NAME));
            for (Integer id : attendance.keySet()) {
                bw.write(id + "\n");
            }
            bw.close();
        } catch (IOException e) {
            System.out.println("Error saving data");
        }
    }

    // Load attendance from file
    public static void loadAttendance() {
        try {
            File file = new File(FILE_NAME);
            if (!file.exists()) return;

            Scanner fileScanner = new Scanner(file);
            while (fileScanner.hasNextInt()) {
                int id = fileScanner.nextInt();
                attendance.put(id, true);
            }
            fileScanner.close();
        } catch (Exception e) {
            System.out.println("Error loading data");
        }
    }
}