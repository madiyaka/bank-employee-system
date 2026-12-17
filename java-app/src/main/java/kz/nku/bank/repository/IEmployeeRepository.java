package kz.nku.bank.repository;

import kz.nku.bank.model.Employee;

import java.util.List;
import java.util.Optional;

/**
 * Repository for {@link Employee}. The business logic ({@code EmployeeService})
 * depends only on this interface, never on PostgreSQL or MongoDB classes.
 */
public interface IEmployeeRepository extends Repository<Employee, Long>, AutoCloseable {

    /** All employees of one department (case-insensitive). */
    List<Employee> findByDepartment(String department);

    Optional<Employee> findByEmail(String email);

    /** Short name of the storage, shown in the console menu. */
    String storageName();

    /** Releases the database connection. */
    @Override
    void close();
}
