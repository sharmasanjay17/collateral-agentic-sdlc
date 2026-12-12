package com.acme.lending.collateral;

import java.math.BigDecimal;
import jakarta.validation.constraints.NotNull;

public record CoverageRequest(
        @NotNull BigDecimal outstandingExposure,
        @NotNull BigDecimal eligibleCollateralValue,
        @NotNull BigDecimal minimumCoverageRatio) { }
