package com.smartsplit.backend.dto;
import lombok.Data;

@Data
public class CreateBillRequest {
    private String billName;
    private String payerName;
}