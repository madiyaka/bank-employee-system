package kz.nku.bank.repository;

/**
 * Unchecked wrapper for database errors (SQLException, MongoException), so that
 * the service layer does not depend on driver-specific exception types.
 */
public class RepositoryException extends RuntimeException {
    public RepositoryException(String message, Throwable cause) {
        super(message, cause);
    }
}
