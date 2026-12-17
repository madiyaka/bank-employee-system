package kz.nku.bank.repository;

import com.mongodb.ConnectionString;
import com.mongodb.MongoClientSettings;
import com.mongodb.MongoException;
import com.mongodb.client.MongoClient;
import com.mongodb.client.MongoClients;
import com.mongodb.client.MongoCollection;
import com.mongodb.client.MongoDatabase;
import com.mongodb.client.model.Collation;
import com.mongodb.client.model.CollationStrength;
import com.mongodb.client.model.FindOneAndUpdateOptions;
import com.mongodb.client.model.ReturnDocument;
import com.mongodb.client.model.Sorts;
import com.mongodb.client.model.Updates;
import kz.nku.bank.model.Employee;
import org.bson.Document;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.concurrent.TimeUnit;

import static com.mongodb.client.model.Filters.eq;

/**
 * {@link IEmployeeRepository} backed by the MongoDB collection {@code employees}.
 * <p>
 * The numeric id is kept in {@code _id}. New ids come from the {@code counters}
 * collection with an atomic {@code $inc}, the usual MongoDB way to get
 * auto-increment ids like PostgreSQL SERIAL.
 */
public class EmployeeMongodbImplementation implements IEmployeeRepository {

    /** Case-insensitive comparison for department / email look-ups. */
    private static final Collation CASE_INSENSITIVE =
            Collation.builder().locale("en").collationStrength(CollationStrength.SECONDARY).build();

    private final MongoClient client;
    private final MongoCollection<Document> employees;
    private final MongoCollection<Document> counters;

    public EmployeeMongodbImplementation(String uri, String databaseName) {
        try {
            MongoClientSettings settings = MongoClientSettings.builder()
                    .applyConnectionString(new ConnectionString(uri))
                    .applyToClusterSettings(b -> b.serverSelectionTimeout(5, TimeUnit.SECONDS))
                    .build();
            this.client = MongoClients.create(settings);
            MongoDatabase db = client.getDatabase(databaseName);
            this.employees = db.getCollection("employees");
            this.counters = db.getCollection("counters");
            db.runCommand(new Document("ping", 1)); // fail fast if the server is unreachable
        } catch (MongoException e) {
            throw new RepositoryException("Cannot connect to MongoDB at " + uri.replaceAll("//[^@/]*@", "//***@")
                    + " (Atlas: check Network Access / IP list)", e);
        }
    }

    @Override
    public Employee save(Employee e) {
        try {
            Employee saved = new Employee(e);
            saved.setId(nextId());
            employees.insertOne(toDocument(saved));
            return saved;
        } catch (MongoException ex) {
            throw new RepositoryException("Insert failed: " + ex.getMessage(), ex);
        }
    }

    @Override
    public Optional<Employee> findById(Long id) {
        return wrap(() -> Optional.ofNullable(employees.find(eq("_id", id)).first())
                .map(EmployeeMongodbImplementation::toEmployee));
    }

    @Override
    public List<Employee> findAll() {
        return wrap(() -> toList(employees.find().sort(Sorts.ascending("_id"))));
    }

    @Override
    public List<Employee> findByDepartment(String department) {
        return wrap(() -> toList(employees.find(eq("department", department))
                .collation(CASE_INSENSITIVE).sort(Sorts.ascending("_id"))));
    }

    @Override
    public Optional<Employee> findByEmail(String email) {
        return wrap(() -> Optional.ofNullable(
                        employees.find(eq("email", email)).collation(CASE_INSENSITIVE).first())
                .map(EmployeeMongodbImplementation::toEmployee));
    }

    @Override
    public boolean update(Employee e) {
        return wrap(() -> employees.replaceOne(eq("_id", e.getId()), toDocument(e)).getMatchedCount() == 1);
    }

    @Override
    public boolean deleteById(Long id) {
        return wrap(() -> employees.deleteOne(eq("_id", id)).getDeletedCount() == 1);
    }

    @Override
    public long count() {
        return wrap(employees::countDocuments);
    }

    @Override
    public String storageName() {
        return "MongoDB";
    }

    @Override
    public void close() {
        client.close();
    }

    // ----------------------------------------------------------------- helpers

    private long nextId() {
        Document counter = counters.findOneAndUpdate(
                eq("_id", "employees"),
                Updates.inc("seq", 1L),
                new FindOneAndUpdateOptions().upsert(true).returnDocument(ReturnDocument.AFTER));
        return ((Number) counter.get("seq")).longValue();
    }

    private static Document toDocument(Employee e) {
        return new Document("_id", e.getId())
                .append("firstName", e.getFirstName())
                .append("lastName", e.getLastName())
                .append("email", e.getEmail())
                .append("position", e.getPosition())
                .append("department", e.getDepartment())
                .append("branchCode", e.getBranchCode())
                .append("salary", e.getSalary().doubleValue())
                .append("hireDate", e.getHireDate().toString())
                .append("active", e.isActive());
    }

    private static Employee toEmployee(Document d) {
        return new Employee(
                ((Number) d.get("_id")).longValue(),
                d.getString("firstName"),
                d.getString("lastName"),
                d.getString("email"),
                d.getString("position"),
                d.getString("department"),
                d.getString("branchCode"),
                new BigDecimal(d.get("salary").toString()).setScale(2, java.math.RoundingMode.HALF_UP),
                LocalDate.parse(d.getString("hireDate")),
                Boolean.TRUE.equals(d.getBoolean("active")));
    }

    private static List<Employee> toList(Iterable<Document> docs) {
        List<Employee> list = new ArrayList<>();
        for (Document d : docs) {
            list.add(toEmployee(d));
        }
        return list;
    }

    /** Runs a driver call and converts MongoException to RepositoryException. */
    private static <R> R wrap(java.util.function.Supplier<R> action) {
        try {
            return action.get();
        } catch (MongoException ex) {
            throw new RepositoryException("MongoDB operation failed: " + ex.getMessage(), ex);
        }
    }
}
