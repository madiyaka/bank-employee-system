package kz.nku.bank.model;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.Objects;

/**
 * Domain entity: an employee of a bank.
 * <p>
 * The class is a plain Java object (POJO) with no database code inside it,
 * so the same object can be stored in PostgreSQL or MongoDB by different
 * repository implementations (encapsulation + separation of concerns).
 */
public class Employee {

    private Long id;               // null until the employee is saved
    private String firstName;
    private String lastName;
    private String email;
    private String position;       // e.g. Teller, Loan Officer, Branch Manager
    private String department;     // e.g. Operations, Lending, Risk
    private String branchCode;     // e.g. PTR-01
    private BigDecimal salary;     // monthly salary, KZT
    private LocalDate hireDate;
    private boolean active = true;

    public Employee() {
    }

    public Employee(Long id, String firstName, String lastName, String email, String position,
                    String department, String branchCode, BigDecimal salary,
                    LocalDate hireDate, boolean active) {
        this.id = id;
        this.firstName = firstName;
        this.lastName = lastName;
        this.email = email;
        this.position = position;
        this.department = department;
        this.branchCode = branchCode;
        this.salary = salary;
        this.hireDate = hireDate;
        this.active = active;
    }

    /** Copy constructor: repositories return copies so callers cannot change stored state by accident. */
    public Employee(Employee other) {
        this(other.id, other.firstName, other.lastName, other.email, other.position,
                other.department, other.branchCode, other.salary, other.hireDate, other.active);
    }

    public String getFullName() {
        return firstName + " " + lastName;
    }

    public Long getId() { return id; }
    public void setId(Long id) { this.id = id; }

    public String getFirstName() { return firstName; }
    public void setFirstName(String firstName) { this.firstName = firstName; }

    public String getLastName() { return lastName; }
    public void setLastName(String lastName) { this.lastName = lastName; }

    public String getEmail() { return email; }
    public void setEmail(String email) { this.email = email; }

    public String getPosition() { return position; }
    public void setPosition(String position) { this.position = position; }

    public String getDepartment() { return department; }
    public void setDepartment(String department) { this.department = department; }

    public String getBranchCode() { return branchCode; }
    public void setBranchCode(String branchCode) { this.branchCode = branchCode; }

    public BigDecimal getSalary() { return salary; }
    public void setSalary(BigDecimal salary) { this.salary = salary; }

    public LocalDate getHireDate() { return hireDate; }
    public void setHireDate(LocalDate hireDate) { this.hireDate = hireDate; }

    public boolean isActive() { return active; }
    public void setActive(boolean active) { this.active = active; }

    @Override
    public boolean equals(Object o) {
        if (this == o) return true;
        if (!(o instanceof Employee e)) return false;
        return id != null && id.equals(e.id);
    }

    @Override
    public int hashCode() {
        return Objects.hashCode(id);
    }

    @Override
    public String toString() {
        return String.format(java.util.Locale.US, "#%-3s %-22s %-18s %-17s %-7s %,13.2f KZT  %s  %s",
                id, getFullName(), position, department, branchCode,
                salary, hireDate, active ? "active" : "inactive");
    }
}
