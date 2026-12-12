package com.acme.lending.collateral;

import java.math.BigDecimal;

public record CoverageResponse(String loanId, BigDecimal coverageRatio, BigDecimal minimumCoverageRatio,
                               CoverageStatus status, String message) { }
