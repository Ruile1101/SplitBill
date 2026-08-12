package com.smartsplit.backend.repository;

import com.smartsplit.backend.model.Bill;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.Optional;

@Repository
public interface BillRepository extends JpaRepository<Bill, Long> {
    Optional<Bill> findByBillCode(String billCode);
    Optional<Bill> findByManagementToken(String managementToken);
}