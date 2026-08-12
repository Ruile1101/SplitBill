package com.smartsplit.backend.controller;

import com.smartsplit.backend.dto.BillResponse;
import com.smartsplit.backend.dto.CreateBillRequest;
import com.smartsplit.backend.service.BillService;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/bills")
@CrossOrigin(origins = "*") // Allows your frontend HTML files to call this API locally
public class BillController {

    private final BillService billService;

    public BillController(BillService billService) {
        this.billService = billService;
    }

    @PostMapping
    public ResponseEntity<BillResponse> createBill(@RequestBody CreateBillRequest request) {
        // Simple input validation check
        if (request.getPayerName() == null || request.getPayerName().trim().isEmpty()) {
            return ResponseEntity.badRequest().build();
        }
        
        BillResponse response = billService.createBill(request);
        return ResponseEntity.ok(response);
    }
}