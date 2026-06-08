import javax.swing.*;
import java.awt.*;
import java.awt.event.*;
import java.util.*;
import java.io.*;

public class ChatbotGUI {

    static HashMap<Integer, Boolean> attendance = new HashMap<>();
    static final String FILE_NAME = "attendance.txt";

    public static void main(String[] args) {

        loadAttendance();

        JFrame frame = new JFrame("Smart Attendance System");
        frame.setSize(400, 400);
        frame.setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        frame.setLayout(new FlowLayout());

        JLabel label = new JLabel("Enter Student ID:");
        JTextField textField = new JTextField(10);

        JButton markBtn = new JButton("Mark Attendance");
        JButton showBtn = new JButton("Show Attendance");

        JTextArea output = new JTextArea(10, 30);
        output.setEditable(false);
        JScrollPane scroll = new JScrollPane(output);

        frame.add(label);
        frame.add(textField);
        frame.add(markBtn);
        frame.add(showBtn);
        frame.add(scroll);

        // Mark Attendance
        markBtn.addActionListener(new ActionListener() {
            public void actionPerformed(ActionEvent e) {
                try {
                    int id = Integer.parseInt(textField.getText());
                    attendance.put(id, true);
                    output.append("Attendance marked for ID: " + id + "\n");
                    textField.setText("");

                    saveAttendance(); // SAVE HERE

                } catch (Exception ex) {
                    output.append("Invalid ID\n");
                }
            }
        });

        // Show Attendance
        showBtn.addActionListener(new ActionListener() {
            public void actionPerformed(ActionEvent e) {
                output.append("---- Attendance List ----\n");
                for (Integer id : attendance.keySet()) {
                    output.append("ID: " + id + " -> Present\n");
                }
                output.append("-------------------------\n");
            }
        });

        frame.setVisible(true);
    }

    // Save Data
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

    // Load Data
    public static void loadAttendance() {
        try {
            File file = new File(FILE_NAME);
            if (!file.exists()) return;

            Scanner sc = new Scanner(file);
            while (sc.hasNextInt()) {
                int id = sc.nextInt();
                attendance.put(id, true);
            }
            sc.close();
        } catch (Exception e) {
            System.out.println("Error loading data");
        }
    }
}