package kz.nku.bank.repository;

/** The storages the application can switch between. */
public enum StorageType {
    POSTGRES, MONGO, MEMORY;

    public static StorageType parse(String value) {
        return switch (value.trim().toLowerCase()) {
            case "postgres", "postgresql", "pg" -> POSTGRES;
            case "mongo", "mongodb" -> MONGO;
            case "memory", "inmemory" -> MEMORY;
            default -> throw new IllegalArgumentException(
                    "Unknown db.type '" + value + "', use postgres, mongo or memory");
        };
    }
}
