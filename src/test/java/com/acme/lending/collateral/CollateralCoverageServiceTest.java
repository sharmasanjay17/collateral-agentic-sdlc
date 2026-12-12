package com.acme.lending.collateral;

import static org.junit.jupiter.api.Assertions.*;
import java.math.BigDecimal;
import org.junit.jupiter.api.Test;

class CollateralCoverageServiceTest {
    private final CollateralCoverageService service = new CollateralCoverageService();
    private CoverageRequest req(String exposure, String collateral, String threshold) {
        return new CoverageRequest(new BigDecimal(exposure), new BigDecimal(collateral), new BigDecimal(threshold));
    }
    @Test void flagsAdequateCoverage() {
        var result = service.calculate("LOAN-778", req("800000", "1000000", "1.10"));
        assertEquals(new BigDecimal("1.2500"), result.coverageRatio());
        assertEquals(CoverageStatus.ADEQUATELY_COVERED, result.status());
    }
    @Test void flagsReviewWhenBelowThreshold() {
        var result = service.calculate("LOAN-778", req("900000", "800000", "1.10"));
        assertEquals(CoverageStatus.REVIEW_REQUIRED, result.status());
    }
    @Test void thresholdIsInclusive() {
        var result = service.calculate("LOAN-778", req("100", "110", "1.10"));
        assertEquals(CoverageStatus.ADEQUATELY_COVERED, result.status());
    }
    @Test void rejectsZeroExposure() {
        assertThrows(IllegalArgumentException.class, () -> service.calculate("L1", req("0", "100", "1.1")));
    }
    @Test void rejectsNegativeCollateral() {
        assertThrows(IllegalArgumentException.class, () -> service.calculate("L1", req("100", "-1", "1.1")));
    }
    @Test void rejectsNonPositiveThreshold() {
        assertThrows(IllegalArgumentException.class, () -> service.calculate("L1", req("100", "100", "0")));
    }
}
