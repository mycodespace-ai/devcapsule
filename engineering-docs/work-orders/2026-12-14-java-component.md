# Java as a selectable component for 0.3.1

The product owner assigned this work on 2026-12-14. The component-catalog
workstream owns implementation and release evidence. Wrapped-projects owns
the removal of `project wrap --java` and the wrapper example. This splits
the [original work order](2026-11-02-wrapped-projects.md) at the boundary
between a project's tools and the foreign sources it contains.

## What a developer should be able to do

I can open a project whose build needs JDK 17, use the same JDK from my
IDE terminal and my agent, and reproduce that selection after a fresh
checkout. Other projects keep their existing Java installation. I do
not edit the base image, shell startup files or foreign repository.

The target user journey on the 0.3.1 CLI is

```sh
devcapsule project config add 'java>=17' --required --because "Build requires Java 17 or newer"
devcapsule project config use java temurin-17 --recommended
```

A minimum admits newer JDKs. A recommendation supplies a default for
eligible checkouts. Show how to select the provider in an existing checkout
and how to verify the effective selection. Explain what to do if another
selection already satisfies the minimum. Neither declaration alone imposes
an exact Java version.

## Acceptance

1. Offer Temurin JDK 17 as a provider of the existing `java` capability.
   Keep the base JDK available by default. Check default, explicit and
   recommended selection, including rejection of an incompatible minimum.
   Existing projects and valid pins continue to work without a new download.
2. Follow the catalog's Adoptium release channel, per-platform artifact and
   checksum conventions for Linux amd64 and arm64. Record the selected pin
   in the lock, verify downloads, reuse the cache offline and test checksum
   failure and upgrade discovery. Keep the optional JDK out of the base.
3. Derive `JAVA_HOME` and the leading JDK bin directory on `PATH` from the
   selected installation. Verify `java`, `javac` and `$JAVA_HOME/bin/java`
   agree in a fresh IDE terminal and agent process. Check fallback to the
   base in a separate project. Record platforms and any unverified paths.
4. Include unit tests for resolution and runtime environment, catalog smoke
   evidence, the release gate and user and engineering docs covering
   installation, use, upgrade and migration from the old wrap hint. Supply
   the release PR and verification instructions to wrapped-projects and
   maintenance before candidate acceptance.

Wrapped-projects will verify the original showcase with
`./gradlew build -x spotlessCheck` in the source, both from a terminal and by
an agent asked only to build. Record the JDK used, result and source status.
The standalone Gradle component remains a separate task. No per-source
toolchain switches, inference from source files or extra JDK baked into
the image are part of this order.
