import java.util.Arrays;
import java.util.Scanner;

public class HeartRateAnalysis {

    private static final Scanner scanner = new Scanner(System.in);

    public static void main(String[] args) {

        int count = 0;
        int[] values = new int[20];

        separator();

        System.out.println("Welcome to HR Analysis");
        System.out.print("Please enter your name: ");
        String name = scanner.nextLine();

        separator();

        System.out.println("Hello, " + name);
        System.out.println("Please answer the following questions truthfully.");
        System.out.println();

        // Age input
        int age = readAge();

        // Sex input
        String sex = readSex();

        // Fitness level input
        int fitnessLevel = readFitnessLevel();

        separator();

        boolean running = true;
        while (running) {
            showMenu();
            int choice = readIntOrInvalid();

            if (choice >= 0 && choice <= 7) {
                switch (choice) {
                    case 1:
                        count = addValue(values, count);
                        break;
                    case 2:
                        showValues(values, count);
                        break;
                    case 3:
                        showAverage(values, count);
                        break;
                    case 4:
                        showMinMax(values, count);
                        break;
                    case 5:
                        showSorted(values, count);
                        break;
                    case 6:
                        showAbnormalValues(values, count, fitnessLevel);
                        break;
                    case 7:
                        showMaxHeartRate(values, count, age);
                        break;
                    case 0:
                        running = false;
                        separator();
                        break;
                }
            } else {
                separator();
                System.out.println("Please enter a number between 0 and 7!");
                separator();
            }
        }
    }

    //
    // INPUT HELPERS
    //

    /** Reads an integer; returns Integer.MIN_VALUE and discards the line if the input is not a number. */
    static int readIntOrInvalid() {
        if (scanner.hasNextInt()) {
            int value = scanner.nextInt();
            scanner.nextLine(); // consume rest of the line
            return value;
        }
        scanner.nextLine(); // discard invalid input
        return Integer.MIN_VALUE;
    }

    //
    // METHODS
    //

    static void separator() {
        System.out.println("------------------------------------------------------------");
    }

    static void showMenu() {
        System.out.println("(1) Add measurement\n(2) Show all measurements\n(3) Calculate average\n(4) Show minimum and maximum\n(5) Show measurements sorted\n(6) Show abnormal values\n(7) Maximum heart rate\n(0) Exit");
        System.out.println();
        System.out.print("Menu (0-7): ");
    }

    static int addValue(int[] values, int count) {
        if (count >= values.length) {
            System.out.println("Storage full! A maximum of " + values.length + " measurements is possible.");
            return count;
        }
        int heartRate = -1;
        boolean invalid = true;
        while (invalid) {
            System.out.print("Enter a heart rate value (30-250): ");
            heartRate = readIntOrInvalid();
            if (heartRate >= 30 && heartRate <= 250) {
                invalid = false;
            } else {
                System.out.println("Invalid value!");
            }
        }
        values[count] = heartRate;
        count++;
        separator();
        return count;
    }

    static void showValues(int[] values, int count) {
        if (count == 0) {
            System.out.println("No measurements available!");
            return;
        }

        separator();

        for (int i = 0; i < count; i++) {
            System.out.println("Measurement " + (i + 1) + ": HR of " + values[i]);
        }

        separator();
    }

    static double average(int[] values, int count) {
        int sum = 0;
        for (int i = 0; i < count; i++) {
            sum += values[i];
        }
        return (double) sum / count;
    }

    static void showAverage(int[] values, int count) {
        if (count == 0) {
            System.out.println("No measurements available!");
            return;
        }
        separator();
        System.out.println("Average: %.2f".formatted(average(values, count)));
        separator();
    }

    static int minimum(int[] values, int count) {
        int min = values[0];
        for (int i = 0; i < count; i++) {
            if (values[i] < min) {
                min = values[i];
            }
        }
        return min;
    }

    static int maximum(int[] values, int count) {
        int max = values[0];
        for (int i = 0; i < count; i++) {
            if (values[i] > max) {
                max = values[i];
            }
        }
        return max;
    }

    static void showMinMax(int[] values, int count) {
        if (count == 0) {
            System.out.println("No measurements available!");
            return;
        }
        separator();
        System.out.println("Maximum: %d".formatted(maximum(values, count)));
        System.out.println("Minimum: %d".formatted(minimum(values, count)));
        separator();
    }

    static void showSorted(int[] values, int count) {
        if (count == 0) {
            System.out.println("No measurements available!");
            return;
        }
        // Sort a copy so the original order (menu item 2) stays unchanged
        int[] sorted = Arrays.copyOf(values, count);
        Arrays.sort(sorted);

        separator();

        for (int i = 0; i < count; i++) {
            System.out.println(sorted[i]);
        }

        separator();
    }

    static void showAbnormalValues(int[] values, int count, int fitnessLevel) {
        if (count == 0) {
            System.out.println("No measurements available!");
            return;
        }

        separator();

        int lowerLimit = adjustedLowerLimit(fitnessLevel);
        boolean found = false;
        System.out.println("Based on your fitness level %d, all values below %d or above 100 are abnormal.".formatted(fitnessLevel, lowerLimit));
        for (int i = 0; i < count; i++) {
            if (values[i] < lowerLimit || values[i] > 100) {
                System.out.println(values[i]);
                found = true;
            }
        }

        if (!found) {
            System.out.println("No abnormal values!");
        }

        separator();
    }

    static int maxHeartRate(int age) {
        return 220 - age;
    }

    static double percentOfMaxHr(int value, int maxHr) {
        return (double) value / maxHr * 100;
    }

    static void showMaxHeartRate(int[] values, int count, int age) {
        int maxHr = maxHeartRate(age);
        separator();

        System.out.println("Your maximum heart rate is: %d".formatted(maxHr));
        System.out.println();

        if (count == 0) {
            System.out.println("No measurements available");
        }
        for (int k = 0; k < count; k++) {
            double percent = percentOfMaxHr(values[k], maxHr);
            System.out.println("%d is %.1f %% of your maximum heart rate".formatted(values[k], percent));
        }
        separator();
    }

    static int adjustedLowerLimit(int fitnessLevel) {
        switch (fitnessLevel) {
            case 1:
                return 60;
            case 2:
                return 55;
            case 3:
                return 50;
            case 4:
                return 45;
            case 5:
                return 40;
            default:
                return 60;
        }
    }

    static int readAge() {
        int age = -1;
        boolean invalid = true;
        while (invalid) {
            System.out.print("Age: ");
            age = readIntOrInvalid();
            if (age >= 0 && age <= 100) {
                invalid = false;
            } else {
                System.out.println("Invalid age!");
            }
        }
        return age;
    }

    static String readSex() {
        String sex = "";
        boolean invalid = true;
        while (invalid) {
            System.out.print("Sex (M = male | F = female): ");
            sex = scanner.nextLine().trim().toUpperCase(); // accept lowercase input too

            switch (sex) {
                case "M":
                case "F":
                    invalid = false;
                    break;
                default:
                    System.out.println("Invalid input!");
            }
        }
        return sex;
    }

    static int readFitnessLevel() {
        int fitnessLevel = 0;
        boolean invalid = true;
        while (invalid) {
            System.out.print("Fitness level (1-5): ");
            fitnessLevel = readIntOrInvalid();
            if (fitnessLevel >= 1 && fitnessLevel <= 5) {
                invalid = false;
            } else {
                System.out.println("Invalid fitness level!");
            }
        }
        return fitnessLevel;
    }
}
