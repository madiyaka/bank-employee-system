package kz.nku.bank.repository;

import kz.nku.bank.model.Employee;

import java.sql.Connection;
import java.sql.Date;
import java.sql.DriverManager;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

/**
 * {@link IEmployeeRepository} backed by a PostgreSQL table {@code employees} (JDBC).
 * Every query uses a PreparedStatement, so user input never becomes part of the SQL text.
 */
public class EmployeePostgresqlImplementation implements IEmployeeRepository {

    private static final String COLUMNS =
            "id, first_name, last_name, email, position, department, branch_code, salary, hire_date, active";

    private final Connection connection;

    public EmployeePostgresqlImplementation(String url, String user, String password) {
        try {
            this.connection = DriverManager.getConnection(url, user, password);
        } catch (SQLException e) {
            throw new RepositoryException("Cannot connect to PostgreSQL at " + url, e);
        }
    }

    @Override
    public Employee save(Employee e) {
        String sql = "INSERT INTO employees (first_name, last_name, email, position, department, "
                + "branch_code, salary, hire_date, active) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?) RETURNING id";
        try (PreparedStatement ps = connection.prepareStatement(sql)) {
            bindFields(ps, e);
            try (ResultSet rs = ps.executeQuery()) {
                rs.next();
                Employee saved = new Employee(e);
                saved.setId(rs.getLong("id"));
                return saved;
            }
        } catch (SQLException ex) {
            throw new RepositoryException("Insert failed: " + ex.getMessage(), ex);
        }
    }

    @Override
    public Optional<Employee> findById(Long id) {
        List<Employee> list = query("SELECT " + COLUMNS + " FROM employees WHERE id = ?", id);
        return list.stream().findFirst();
    }

    @Override
    public List<Employee> findAll() {
        return query("SELECT " + COLUMNS + " FROM employees ORDER BY id");
    }

    @Override
    public List<Employee> findByDepartment(String department) {
        return query("SELECT " + COLUMNS + " FROM employees WHERE LOWER(department) = LOWER(?) ORDER BY id",
                department);
    }

    @Override
    public Optional<Employee> findByEmail(String email) {
        return query("SELECT " + COLUMNS + " FROM employees WHERE LOWER(email) = LOWER(?)", email)
                .stream().findFirst();
    }

    @Override
    public boolean update(Employee e) {
        String sql = "UPDATE employees SET first_name = ?, last_name = ?, email = ?, position = ?, "
                + "department = ?, branch_code = ?, salary = ?, hire_date = ?, active = ? WHERE id = ?";
        try (PreparedStatement ps = connection.prepareStatement(sql)) {
            bindFields(ps, e);
            ps.setLong(10, e.getId());
            return ps.executeUpdate() == 1;
        } catch (SQLException ex) {
            throw new RepositoryException("Update failed: " + ex.getMessage(), ex);
        }
    }

    @Override
    public boolean deleteById(Long id) {
        try (PreparedStatement ps = connection.prepareStatement("DELETE FROM employees WHERE id = ?")) {
            ps.setLong(1, id);
            return ps.executeUpdate() == 1;
        } catch (SQLException ex) {
            throw new RepositoryException("Delete failed: " + ex.getMessage(), ex);
        }
    }

    @Override
    public long count() {
        try (Statement st = connection.createStatement();
             ResultSet rs = st.executeQuery("SELECT COUNT(*) FROM employees")) {
            rs.next();
            return rs.getLong(1);
        } catch (SQLException ex) {
            throw new RepositoryException("Count failed: " + ex.getMessage(), ex);
        }
    }

    @Override
    public String storageName() {
        return "PostgreSQL";
    }

    @Override
    public void close() {
        try {
            connection.close();
        } catch (SQLException ignored) {
            // nothing useful can be done when closing fails
        }
    }

    // ----------------------------------------------------------------- helpers

    /** Binds the 9 non-id fields to parameters 1..9 (same order as in INSERT/UPDATE). */
    private static void bindFields(PreparedStatement ps, Employee e) throws SQLException {
        ps.setString(1, e.getFirstName());
        ps.setString(2, e.getLastName());
        ps.setString(3, e.getEmail());
        ps.setString(4, e.getPosition());
        ps.setString(5, e.getDepartment());
        ps.setString(6, e.getBranchCode());
        ps.setBigDecimal(7, e.getSalary());
        ps.setDate(8, Date.valueOf(e.getHireDate()));
        ps.setBoolean(9, e.isActive());
    }

    private List<Employee> query(String sql, Object... params) {
        try (PreparedStatement ps = connection.prepareStatement(sql)) {
            for (int i = 0; i < params.length; i++) {
                ps.setObject(i + 1, params[i]);
            }
            try (ResultSet rs = ps.executeQuery()) {
                List<Employee> result = new ArrayList<>();
                while (rs.next()) {
                    result.add(mapRow(rs));
                }
                return result;
            }
        } catch (SQLException ex) {
            throw new RepositoryException("Query failed: " + ex.getMessage(), ex);
        }
    }

    private static Employee mapRow(ResultSet rs) throws SQLException {
        return new Employee(
                rs.getLong("id"),
                rs.getString("first_name"),
                rs.getString("last_name"),
                rs.getString("email"),
                rs.getString("position"),
                rs.getString("department"),
                rs.getString("branch_code"),
                rs.getBigDecimal("salary"),
                rs.getDate("hire_date").toLocalDate(),
                rs.getBoolean("active"));
    }
}
