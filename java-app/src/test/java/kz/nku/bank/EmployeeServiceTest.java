package kz.nku.bank;

import kz.nku.bank.config.AppConfig;
import kz.nku.bank.model.Employee;
import kz.nku.bank.repository.IEmployeeRepository;
import kz.nku.bank.repository.EmployeeInMemoryImplementation;
import kz.nku.bank.repository.RepositoryFactory;
import kz.nku.bank.repository.StorageType;
import kz.nku.bank.service.EmployeeService;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Assumptions;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.EnumSource;

import java.math.BigDecimal;
import java.time.LocalDate;

import static org.junit.jupiter.api.Assertions.*;

/**
 * The same test runs against every storage. MEMORY always runs; POSTGRES and
 * MONGO run when TEST_DB is set (e.g. TEST_DB=postgres,mongo) and the databases
 * from config.properties are reachable. Identical results prove the business
 * logic does not depend on the repository implementation.
 */
class EmployeeServiceTest {

    private IEmployeeRepository repository;

    private EmployeeService serviceFor(StorageType type) {
        if (type == StorageType.MEMORY) {
            repository = new EmployeeInMemoryImplementation();
        } else {
            String wanted = System.getenv().getOrDefault("TEST_DB", "");
            Assumptions.assumeTrue(wanted.toLowerCase().contains(type.name().toLowerCase()),
                    "set TEST_DB to include " + type.name().toLowerCase());
            repository = RepositoryFactory.create(type, AppConfig.load());
        }
        return new EmployeeService(repository);
    }

    @AfterEach
    void close() {
        if (repository != null) {
            repository.close();
        }
    }

    private static Employee sample(String email) {
        return new Employee(null, "Test", "Employee", email, "Teller", "Operations",
                "PTR-01", new BigDecimal("300000.00"), LocalDate.of(2024, 1, 15), true);
    }

    @ParameterizedTest
    @EnumSource(StorageType.class)
    void fullCrudCycle(StorageType type) {
        EmployeeService service = serviceFor(type);
        long before = service.count();
        String email = "junit." + System.nanoTime() + "@nkbank.kz";

        Employee hired = service.hire(sample(email));                 // CREATE
        assertNotNull(hired.getId());
        assertEquals(before + 1, service.count());

        Employee read = service.getById(hired.getId());               // READ
        assertEquals(email, read.getEmail());
        assertEquals(0, new BigDecimal("300000.00").compareTo(read.getSalary()));
        assertTrue(service.listByDepartment("operations").contains(read));

        Employee raised = service.raiseSalary(hired.getId(), 10);     // UPDATE
        assertEquals(0, new BigDecimal("330000.00").compareTo(service.getById(hired.getId()).getSalary()));
        assertEquals(raised.getSalary(), service.getById(hired.getId()).getSalary());

        service.transfer(hired.getId(), "ast-01");
        assertEquals("AST-01", service.getById(hired.getId()).getBranchCode());

        service.fire(hired.getId());                                  // DELETE
        assertEquals(before, service.count());
        assertThrows(EmployeeService.NotFoundException.class, () -> service.getById(hired.getId()));
    }

    @ParameterizedTest
    @EnumSource(StorageType.class)
    void rulesAreCheckedBeforeSaving(StorageType type) {
        EmployeeService service = serviceFor(type);
        String email = "dup." + System.nanoTime() + "@nkbank.kz";
        Employee first = service.hire(sample(email));
        try {
            assertThrows(EmployeeService.ValidationException.class, () -> service.hire(sample(email)));

            Employee badBranch = sample("x" + email);
            badBranch.setBranchCode("Petropavl");
            assertThrows(EmployeeService.ValidationException.class, () -> service.hire(badBranch));

            Employee negative = sample("y" + email);
            negative.setSalary(new BigDecimal("-1"));
            assertThrows(EmployeeService.ValidationException.class, () -> service.hire(negative));

            assertThrows(EmployeeService.ValidationException.class, () -> service.raiseSalary(first.getId(), 80));
        } finally {
            service.fire(first.getId());
        }
    }

    @ParameterizedTest
    @EnumSource(StorageType.class)
    void deactivatedEmployeeIsLeftOutOfPayroll(StorageType type) {
        EmployeeService service = serviceFor(type);
        BigDecimal before = service.monthlyPayroll();
        Employee e = service.hire(sample("pay." + System.nanoTime() + "@nkbank.kz"));
        try {
            assertEquals(0, before.add(new BigDecimal("300000")).compareTo(service.monthlyPayroll()));
            service.deactivate(e.getId());
            assertEquals(0, before.compareTo(service.monthlyPayroll()));
        } finally {
            service.fire(e.getId());
        }
    }
}
