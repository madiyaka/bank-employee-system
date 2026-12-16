package kz.nku.bank.repository;

import kz.nku.bank.config.AppConfig;

/**
 * Factory: the only place that knows the concrete repository classes.
 * Switching storage = changing {@code db.type}; the service and the console UI
 * receive an {@link EmployeeRepository} and work the same way with any of them.
 */
public final class RepositoryFactory {

    private RepositoryFactory() {
    }

    public static EmployeeRepository create(StorageType type, AppConfig config) {
        return switch (type) {
            case POSTGRES -> new PostgresEmployeeRepository(
                    config.get("pg.url"), config.get("pg.user"), config.get("pg.password"));
            case MONGO -> new MongoEmployeeRepository(
                    config.get("mongo.uri"), config.get("mongo.database"));
            case MEMORY -> new InMemoryEmployeeRepository();
        };
    }
}
