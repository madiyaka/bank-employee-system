package kz.nku.bank.repository;

import kz.nku.bank.model.Employee;

import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.TreeMap;
import java.util.concurrent.atomic.AtomicLong;

/**
 * {@link IEmployeeRepository} that keeps data in a map. Used by the self-test and
 * for a demo without any database; it also shows that a third storage can be
 * added without touching the service layer.
 */
public class EmployeeInMemoryImplementation implements IEmployeeRepository {

    private final Map<Long, Employee> store = new TreeMap<>();
    private final AtomicLong sequence = new AtomicLong();

    @Override
    public Employee save(Employee e) {
        Employee saved = new Employee(e);
        saved.setId(sequence.incrementAndGet());
        store.put(saved.getId(), saved);
        return new Employee(saved);
    }

    @Override
    public Optional<Employee> findById(Long id) {
        return Optional.ofNullable(store.get(id)).map(Employee::new);
    }

    @Override
    public List<Employee> findAll() {
        return store.values().stream().map(Employee::new).toList();
    }

    @Override
    public List<Employee> findByDepartment(String department) {
        return store.values().stream()
                .filter(e -> e.getDepartment().equalsIgnoreCase(department))
                .map(Employee::new).toList();
    }

    @Override
    public Optional<Employee> findByEmail(String email) {
        return store.values().stream()
                .filter(e -> e.getEmail().equalsIgnoreCase(email))
                .findFirst().map(Employee::new);
    }

    @Override
    public boolean update(Employee e) {
        if (!store.containsKey(e.getId())) {
            return false;
        }
        store.put(e.getId(), new Employee(e));
        return true;
    }

    @Override
    public boolean deleteById(Long id) {
        return store.remove(id) != null;
    }

    @Override
    public long count() {
        return store.size();
    }

    @Override
    public String storageName() {
        return "In-memory";
    }

    @Override
    public void close() {
        store.clear();
    }
}
