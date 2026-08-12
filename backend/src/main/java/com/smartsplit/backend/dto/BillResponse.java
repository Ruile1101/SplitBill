package com.smartsplit.backend.dto;
import lombok.Data;

@Data
public class BillResponse {
    private String billCode;
    private String managementToken;
    private String payerName;
    private String status;
}