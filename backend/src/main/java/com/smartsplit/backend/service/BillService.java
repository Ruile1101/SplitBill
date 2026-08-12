package com.smartsplit.backend.service;

import com.smartsplit.backend.dto.BillResponse;
import com.smartsplit.backend.dto.CreateBillRequest;
import com.smartsplit.backend.model.Bill;
import com.smartsplit.backend.repository.BillRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.UUID;
import java.util.Random;

@Service
public class BillService {

    private final BillRepository billRepository;

    public BillService(BillRepository billRepository) {
        this.billRepository = billRepository;
    }

    @Transactional
    public BillResponse createBill(CreateBillRequest request) {
        Bill bill = new Bill();
        bill.setPayerName(request.getPayerName());

        bill.setManagementToken(UUID.randomUUID().toString());
        bill.setBillCode(generateBillCode());
        
        Bill savedBill = billRepository.save(bill);

        BillResponse response = new BillResponse();
        response.setBillCode(savedBill.getBillCode());
        response.setManagementToken(savedBill.getManagementToken());
        response.setPayerName(savedBill.getPayerName());
        response.setStatus(savedBill.getStatus().name());
        
        return response;
    }

    private String generateBillCode() {
        String chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789";
        StringBuilder code = new StringBuilder("BILL-");
        Random random = new Random();
        for (int i = 0; i < 6; i++) {
            code.append(chars.charAt(random.nextInt(chars.length())));
        }
        return code.toString();
    }
}