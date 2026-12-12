package com.acme.lending.collateral;

import java.math.BigDecimal;
import java.math.RoundingMode;
import org.springframework.stereotype.Service;

@Service
public class CollateralCoverageService {
    public CoverageResponse calculate(String loanId, CoverageRequest request) {
        validate(request);
        BigDecimal ratio = request.eligibleCollateralValue()
                .divide(request.outstandingExposure(), 4, RoundingMode.HALF_UP);
        boolean covered = ratio.compareTo(request.minimumCoverageRatio()) >= 0;
        CoverageStatus status = covered ? CoverageStatus.ADEQUATELY_COVERED : CoverageStatus.REVIEW_REQUIRED;
        String message = covered ? "Collateral coverage meets the minimum threshold"
                : "Collateral coverage is below the minimum threshold; review required";
        return new CoverageResponse(loanId, ratio, request.minimumCoverageRatio(), status, message);
    }

    private void validate(CoverageRequest request) {
        if (request == null || request.outstandingExposure() == null
                || request.eligibleCollateralValue() == null || request.minimumCoverageRatio() == null) {
            throw new IllegalArgumentException("All request fields are required");
        }
        if (request.outstandingExposure().compareTo(BigDecimal.ZERO) <= 0) {
            throw new IllegalArgumentException("Outstanding exposure must be greater than zero");
        }
        if (request.eligibleCollateralValue().compareTo(BigDecimal.ZERO) < 0) {
            throw new IllegalArgumentException("Eligible collateral value cannot be negative");
        }
        if (request.minimumCoverageRatio().compareTo(BigDecimal.ZERO) <= 0) {
            throw new IllegalArgumentException("Minimum coverage ratio must be greater than zero");
        }
    }
}
