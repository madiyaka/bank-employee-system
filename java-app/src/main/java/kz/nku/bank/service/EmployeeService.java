package kz.nku.bank.service;

import kz.nku.bank.model.Employee;
import kz.nku.bank.repository.IEmployeeRepository;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.LocalDate;
import java.util.List;
import java.util.regex.Pattern;

/**
 * Business logic for bank employees.
 * <p>
 * It is written only against the {@link IEmployeeRepository} interface
 * (dependency injection through the constructor), so the same code runs on
 * PostgreSQL, MongoDB or the in-memory store — this is the polymorphism the
 * Repository Pattern gives us.
 */
public class EmployeeService {

    private static final Pattern EMAIL = Pattern.compile("^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$");
    private static final Pattern BRANCH_CODE = Pattern.compile("^[A-Z]{3}-\\d{2}$");

    private final IEmployeeRepository repository;

    public EmployeeService(IEmployeeRepository repository) {
        this.repository = repository;
    }

    public String storageName() {
        return repository.storageName();
    }

    /** Hires a new employee after validating the data; e-mail must be unique. */
    public Employee hire(Employee e) {
        validate(e);
        repository.findByEmail(e.getEmail()).ifPresent(other -> {
            throw new ValidationException("E-mail " + e.getEmail() + " is already used by employee #" + other.getId());
        });
        if (e.getHireDate() == null) {
            e.setHireDate(LocalDate.now());
        }
        return repository.save(e);
    }

    public List<Employee> listAll() {
        return repository.findAll();
    }

    public Employee getById(long id) {
        return repository.findById(id).orElseThrow(() -> new NotFoundException(id));
    }

    public List<Employee> listByDepartment(String department) {
        return repository.findByDepartment(department);
    }

    /** Replaces the employee data (all fields). */
    public Employee updateEmployee(Employee e) {
        validate(e);
        repository.findByEmail(e.getEmail())
                .filter(other -> !other.getId().equals(e.getId()))
                .ifPresent(other -> {
                    throw new ValidationException("E-mail " + e.getEmail() + " is already used by employee #" + other.getId());
                });
        if (!repository.update(e)) {
            throw new NotFoundException(e.getId());
        }
        return e;
    }

    /** Raises the salary by a percentage (0 < percent <= 50), rounded to 2 decimals. */
    public Employee raiseSalary(long id, double percent) {
        if (percent <= 0 || percent > 50) {
            throw new ValidationException("Raise must be between 0 and 50 percent");
        }
        Employee e = getById(id);
        BigDecimal factor = BigDecimal.ONE.add(BigDecimal.valueOf(percent).movePointLeft(2));
        e.setSalary(e.getSalary().multiply(factor).setScale(2, RoundingMode.HALF_UP));
        repository.update(e);
        return e;
    }

    /** Moves an employee to another branch. */
    public Employee transfer(long id, String newBranchCode) {
        Employee e = getById(id);
        e.setBranchCode(newBranchCode.trim().toUpperCase());
        return updateEmployee(e);
    }

    /** Soft delete: the employee stays in the database but becomes inactive. */
    public Employee deactivate(long id) {
        Employee e = getById(id);
        e.setActive(false);
        repository.update(e);
        return e;
    }

    /** Hard delete. */
    public void fire(long id) {
        if (!repository.deleteById(id)) {
            throw new NotFoundException(id);
        }
    }

    /** Monthly payroll of all active employees. */
    public BigDecimal monthlyPayroll() {
        return repository.findAll().stream()
                .filter(Employee::isActive)
                .map(Employee::getSalary)
                .reduce(BigDecimal.ZERO, BigDecimal::add);
    }

    public long count() {
        return repository.count();
    }

    private static void validate(Employee e) {
        requireText(e.getFirstName(), "First name");
        requireText(e.getLastName(), "Last name");
        requireText(e.getPosition(), "Position");
        requireText(e.getDepartment(), "Department");
        if (e.getEmail() == null || !EMAIL.matcher(e.getEmail()).matches()) {
            throw new ValidationException("E-mail is not valid");
        }
        if (e.getBranchCode() == null || !BRANCH_CODE.matcher(e.getBranchCode()).matches()) {
            throw new ValidationException("Branch code must look like PTR-01");
        }
        if (e.getSalary() == null || e.getSalary().signum() < 0) {
            throw new ValidationException("Salary must be 0 or more");
        }
        if (e.getHireDate() != null && e.getHireDate().isAfter(LocalDate.now())) {
            throw new ValidationException("Hire date cannot be in the future");
        }
    }

    private static void requireText(String value, String field) {
        if (value == null || value.isBlank()) {
            throw new ValidationException(field + " is required");
        }
    }

    /** Thrown when input data breaks a business rule. */
    public static class ValidationException extends RuntimeException {
        public ValidationException(String message) {
            super(message);
        }
    }

    /** Thrown when no employee has the given id. */
    public static class NotFoundException extends RuntimeException {
        public NotFoundException(Long id) {
            super("Employee #" + id + " not found");
        }
    }
}
