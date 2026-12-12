package com.acme.lending.collateral;

import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.http.ResponseEntity;

@RestController
@RequestMapping("/api/v1/loans")
public class CollateralCoverageController {
    private final CollateralCoverageService service;
    public CollateralCoverageController(CollateralCoverageService service) { this.service = service; }

    @PostMapping("/{loanId}/collateral-coverage")
    public CoverageResponse calculate(@PathVariable String loanId, @Valid @RequestBody CoverageRequest request) {
        if (loanId == null || loanId.isBlank()) throw new IllegalArgumentException("Loan ID is required");
        return service.calculate(loanId, request);
    }
}

@RestControllerAdvice
class ApiExceptionHandler {
    @ExceptionHandler(IllegalArgumentException.class)
    ResponseEntity<ApiError> handleIllegalArgument(IllegalArgumentException ex) {
        return ResponseEntity.status(HttpStatus.BAD_REQUEST).body(new ApiError("INVALID_REQUEST", ex.getMessage()));
    }
    record ApiError(String code, String message) { }
}
