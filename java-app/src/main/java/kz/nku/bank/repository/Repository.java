package kz.nku.bank.repository;

import java.util.List;
import java.util.Optional;

/**
 * Generic CRUD contract of the Repository Pattern.
 *
 * @param <T>  entity type
 * @param <ID> type of the entity identifier
 */
public interface Repository<T, ID> {

    /** CREATE: stores a new entity and returns it with the generated id. */
    T save(T entity);

    /** READ one: empty Optional when nothing has this id. */
    Optional<T> findById(ID id);

    /** READ all, ordered by id. */
    List<T> findAll();

    /** UPDATE: replaces the stored entity that has entity.getId(); false if it does not exist. */
    boolean update(T entity);

    /** DELETE: false if nothing had this id. */
    boolean deleteById(ID id);

    long count();
}
