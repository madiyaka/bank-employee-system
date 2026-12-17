package kz.nku.bank;

import kz.nku.bank.config.AppConfig;
import kz.nku.bank.model.Employee;
import kz.nku.bank.repository.IEmployeeRepository;
import kz.nku.bank.repository.RepositoryException;
import kz.nku.bank.repository.RepositoryFactory;
import kz.nku.bank.repository.StorageType;
import kz.nku.bank.service.EmployeeService;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.format.DateTimeParseException;
import java.util.List;
import java.util.Scanner;

/**
 * Console client: "Employee in a Banking System".
 * <p>
 * Usage:
 * <pre>
 *   java ... kz.nku.bank.EmployeeRepositoryMain                 -> menu, storage from db.type
 *   java ... kz.nku.bank.EmployeeRepositoryMain mongo           -> menu on MongoDB
 *   java ... kz.nku.bank.EmployeeRepositoryMain postgres demo   -> scripted CRUD demo on PostgreSQL
 * </pre>
 * This class never names EmployeePostgresqlImplementation or EmployeeMongodbImplementation:
 * it gets an {@link IEmployeeRepository} from the factory and talks to the service.
 *
 * @author Seilkhan Madiyar Kuanyshuly, ISU(US)-24-1-a
 */
public class EmployeeRepositoryMain {

    private final Scanner in = new Scanner(System.in);
    private final AppConfig config;
    private IEmployeeRepository repository;
    private EmployeeService service;

    private EmployeeRepositoryMain(AppConfig config) {
        this.config = config;
    }

    public static void main(String[] args) {
        AppConfig config = AppConfig.load();
        StorageType type = StorageType.parse(args.length > 0 ? args[0] : config.get("db.type"));
        boolean demo = args.length > 1 && args[1].equalsIgnoreCase("demo");

        EmployeeRepositoryMain app = new EmployeeRepositoryMain(config);
        try {
            app.connect(type);
            if (demo) {
                runDemo(app.service);
            } else {
                app.menu();
            }
        } catch (RepositoryException e) {
            System.err.println("Database error: " + e.getMessage());
            if (e.getCause() != null) {
                System.err.println("  cause: " + e.getCause().getMessage());
            }
            System.exit(1);
        } finally {
            app.disconnect();
        }
    }

    private void connect(StorageType type) {
        // Open the new storage first: if it fails, the program keeps working with the old one.
        IEmployeeRepository next = RepositoryFactory.create(type, config);
        disconnect();
        repository = next;
        service = new EmployeeService(repository);   // the same service class for every storage
        System.out.println("Connected to " + service.storageName() + ".");
    }

    private void disconnect() {
        if (repository != null) {
            repository.close();
            repository = null;
        }
    }

    // ------------------------------------------------------------------ menu

    private void menu() {
        while (true) {
            System.out.printf("%n===== Bank Employees [%s] =====%n", service.storageName());
            System.out.println("1. List all employees");
            System.out.println("2. Find employee by id");
            System.out.println("3. List employees of a department");
            System.out.println("4. Hire (add) employee");
            System.out.println("5. Update employee");
            System.out.println("6. Raise salary");
            System.out.println("7. Transfer to another branch");
            System.out.println("8. Deactivate employee");
            System.out.println("9. Delete employee");
            System.out.println("10. Monthly payroll");
            System.out.println("11. Switch storage (PostgreSQL / MongoDB / memory)");
            System.out.println("0. Exit");
            String choice = ask("Choose");
            try {
                switch (choice) {
                    case "1" -> print(service.listAll());
                    case "2" -> System.out.println(service.getById(askLong("Id")));
                    case "3" -> print(service.listByDepartment(ask("Department")));
                    case "4" -> System.out.println("Hired: " + service.hire(readEmployee(new Employee())));
                    case "5" -> {
                        Employee e = service.getById(askLong("Id"));
                        System.out.println("Current: " + e + "\n(press Enter to keep a value)");
                        System.out.println("Updated: " + service.updateEmployee(readEmployee(e)));
                    }
                    case "6" -> System.out.println("New salary: "
                            + service.raiseSalary(askLong("Id"), Double.parseDouble(ask("Raise, %"))));
                    case "7" -> System.out.println("Transferred: "
                            + service.transfer(askLong("Id"), ask("New branch code (e.g. AST-01)")));
                    case "8" -> System.out.println("Deactivated: " + service.deactivate(askLong("Id")));
                    case "9" -> {
                        long id = askLong("Id");
                        if (ask("Delete #" + id + " permanently? (y/n)").equalsIgnoreCase("y")) {
                            service.fire(id);
                            System.out.println("Deleted.");
                        }
                    }
                    case "10" -> System.out.printf(java.util.Locale.US, "Monthly payroll of active employees: %,.2f KZT%n",
                            service.monthlyPayroll());
                    case "11" -> connect(StorageType.parse(ask("postgres / mongo / memory")));
                    case "0" -> {
                        return;
                    }
                    default -> System.out.println("Unknown option.");
                }
            } catch (EmployeeService.ValidationException | EmployeeService.NotFoundException
                     | IllegalArgumentException | DateTimeParseException e) {
                System.out.println("! " + e.getMessage());
            } catch (RepositoryException e) {
                System.out.println("! Database error: " + e.getMessage());
            }
        }
    }

    /** Asks for every field; an empty answer keeps the current value (used by update). */
    private Employee readEmployee(Employee e) {
        e.setFirstName(askOr("First name", e.getFirstName()));
        e.setLastName(askOr("Last name", e.getLastName()));
        e.setEmail(askOr("E-mail", e.getEmail()));
        e.setPosition(askOr("Position", e.getPosition()));
        e.setDepartment(askOr("Department", e.getDepartment()));
        e.setBranchCode(askOr("Branch code (e.g. PTR-01)", e.getBranchCode()).toUpperCase());
        String salary = askOr("Salary, KZT", e.getSalary() == null ? null : e.getSalary().toPlainString());
        e.setSalary(new BigDecimal(salary));
        String date = askOr("Hire date yyyy-mm-dd", e.getHireDate() == null ? LocalDate.now().toString()
                : e.getHireDate().toString());
        e.setHireDate(LocalDate.parse(date));
        return e;
    }

    private String ask(String label) {
        System.out.print(label + ": ");
        return in.hasNextLine() ? in.nextLine().trim() : "0";
    }

    private String askOr(String label, String current) {
        String value = ask(current == null ? label : label + " [" + current + "]");
        return value.isEmpty() && current != null ? current : value;
    }

    private long askLong(String label) {
        return Long.parseLong(ask(label));
    }

    private static void print(List<Employee> list) {
        if (list.isEmpty()) {
            System.out.println("(no employees)");
        }
        list.forEach(System.out::println);
    }

    // ------------------------------------------------------------------ demo

    /** Non-interactive walk through every CRUD operation, used in the defense. */
    static void runDemo(EmployeeService service) {
        System.out.println("\n--- CRUD demo on " + service.storageName() + " ---");
        System.out.println("Employees before: " + service.count());

        Employee hired = service.hire(new Employee(null, "Madiyar", "Seilkhan",
                "demo." + System.currentTimeMillis() + "@nkbank.kz", "Teller", "Operations",
                "PTR-01", new BigDecimal("350000.00"), LocalDate.now(), true));
        System.out.println("CREATE  -> " + hired);

        System.out.println("READ    -> " + service.getById(hired.getId()));

        System.out.println("UPDATE  -> raise 10%: " + service.raiseSalary(hired.getId(), 10));
        System.out.println("UPDATE  -> transfer:  " + service.transfer(hired.getId(), "AST-01"));

        System.out.println("READ ALL:");
        print(service.listAll());
        System.out.printf(java.util.Locale.US, "Payroll: %,.2f KZT%n", service.monthlyPayroll());

        service.fire(hired.getId());
        System.out.println("DELETE  -> #" + hired.getId() + " removed, employees now: " + service.count());
    }
}
