# Currency-translation identity specification

## Required identities

- `translation-oci-after-tax`: pretax foreign-currency translation OCI − related tax expense (or + tax benefit under the stored sign convention) = after-tax translation OCI.
- `cta-rollforward`: beginning cumulative translation adjustment + current translation OCI after tax + signed reclassifications + ownership/NCI movements + other explicitly disclosed CTA movements = ending CTA.

## Controls

Match parent versus noncontrolling-interest scope and pretax versus after-tax presentation. Reclassification on disposal is not current translation. Transaction gains/losses generally affect earnings, while translation adjustments generally affect OCI; do not combine them. The cash-flow statement’s exchange-rate effect on cash is a different identity and cannot plug the CTA rollforward.
