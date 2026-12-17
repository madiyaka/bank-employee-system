package kz.nku.bank.repository;

import kz.nku.bank.config.AppConfig;

/**
 * Factory: the only place that knows the concrete repository classes.
 * Switching storage = changing {@code db.type}; the service and the console UI
 * receive an {@link IEmployeeRepository} and work the same way with any of them.
 */
public final class RepositoryFactory {

    private RepositoryFactory() {
    }

    public static IEmployeeRepository create(StorageType type, AppConfig config) {
        return switch (type) {
            case POSTGRES -> new EmployeePostgresqlImplementation(
                    config.get("pg.url"), config.get("pg.user"), config.get("pg.password"));
            case MONGO -> new EmployeeMongodbImplementation(
                    config.get("mongo.uri"), config.get("mongo.database"));
            case MEMORY -> new EmployeeInMemoryImplementation();
        };
    }
}
