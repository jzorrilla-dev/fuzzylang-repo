"""
XNOR Example: Sensor Validation and Synchronization

This example demonstrates the XNOR (equivalence) operator for:
1. Validating agreement between redundant sensors
2. Checking synchronization between periodic systems
3. Detecting system coherence
"""

from fuzzylang import TRUE, FALSE, PRO, LOOP, xnor
import time


def sensor_redundancy_example():
    """
    Example 1: Redundant Sensor Validation
    
    Two sensors measuring the same thing with different reliability levels.
    XNOR tells us how often they agree.
    """
    print("=" * 60)
    print("EXAMPLE 1: Redundant Sensor Validation")
    print("=" * 60)
    
    # Two sensors with different reliability
    sensor_a = PRO(90)  # High-quality sensor: 90% reliable
    sensor_b = PRO(75)  # Backup sensor: 75% reliable
    
    # XNOR tells us the probability that both sensors agree
    agreement = sensor_a.xnor(sensor_b)
    print(f"\nSensor A reliability: {sensor_a}")
    print(f"Sensor B reliability: {sensor_b}")
    print(f"Agreement probability: {agreement}")
    
    # Mathematical explanation:
    # P(agree) = P(AANDB) + P(NOTAANDNOTB)
    #          = 0.90*0.75 + 0.10*0.25
    #          = 0.675 + 0.025 = 0.70 (70%)
    print(f"\nCalculation: 90%*75% + 10%*25% = {90*75//100}% + {10*25//100}% = 69% (integer math)")
    
    # Simulate readings
    print("\nSimulating 20 sensor readings:")
    matches = 0
    for i in range(20):
        reading_a = sensor_a.evaluate()
        reading_b = sensor_b.evaluate()
        match = reading_a == reading_b
        matches += match
        status = "[OK] AGREE" if match else "[X] DISAGREE"
        print(f"  Reading {i+1:2d}: A={reading_a!s:5} B={reading_b!s:5} {status}")
    
    print(f"\nActual agreement rate: {matches}/20 = {matches*5}%")
    print(f"Expected agreement rate: ~70%")


def system_coherence_example():
    """
    Example 2: System Coherence Check
    
    Check if a primary system and its backup are in the same state.
    """
    print("\n" + "=" * 60)
    print("EXAMPLE 2: System Coherence Check")
    print("=" * 60)
    
    # Primary system is definitely operational
    primary = TRUE
    
    # Backup system has 85% uptime
    backup = PRO(85)
    
    # XNOR tells us if both have the same operational state
    coherence = primary.xnor(backup)
    print(f"\nPrimary system: {primary}")
    print(f"Backup system: {backup}")
    print(f"Coherence (same state): {coherence}")
    print(f"\nInterpretation: Both systems are in the same state {coherence.value}% of the time")
    
    # When backup is FALSE (15% of time), it's different from primary (TRUE)
    # So they match 85% of the time
    print(f"\nExplanation: Backup matches primary when backup is UP (85% of time)")


def synchronized_clocks_example():
    """
    Example 3: Clock Synchronization
    
    Demonstrate how XNOR detects synchronization between periodic systems.
    """
    print("\n" + "=" * 60)
    print("EXAMPLE 3: Clock Synchronization")
    print("=" * 60)
    
    # Two clocks with same period, created at the same time
    print("\nCreating two synchronized clocks (1-second period)...")
    clock_a = LOOP(1000)  # 1 second period
    clock_b = LOOP(1000)  # 1 second period
    
    # XNOR should detect they are synchronized
    sync_status = clock_a.xnor(clock_b)
    print(f"Clock A: {clock_a}")
    print(f"Clock B: {clock_b}")
    print(f"Synchronization status: {sync_status}")
    print("\n[OK] Both clocks are synchronized (created at same time)")
    
    # Clocks with different periods
    print("\n" + "-" * 40)
    print("\nClocks with different periods...")
    clock_fast = LOOP(500)   # 0.5 second period
    clock_slow = LOOP(1000)  # 1 second period
    
    sync_status = clock_fast.xnor(clock_slow)
    print(f"Fast clock: {clock_fast}")
    print(f"Slow clock: {clock_slow}")
    print(f"Synchronization status: {sync_status}")
    print("\n[X] Different periods = maximum uncertainty (PRO(50))")


def security_validation_example():
    """
    Example 4: Multi-Factor Security Validation
    
    Use XNOR to validate that multiple security factors agree.
    """
    print("\n" + "=" * 60)
    print("EXAMPLE 4: Multi-Factor Security Validation")
    print("=" * 60)
    
    # Three authentication factors
    password = PRO(95)      # 95% confident password is correct
    fingerprint = PRO(90)   # 90% confident fingerprint matches
    token = TRUE            # Hardware token is definitely present
    
    print(f"\nAuthentication factors:")
    print(f"  Password match: {password}")
    print(f"  Fingerprint match: {fingerprint}")
    print(f"  Hardware token: {token}")
    
    # Check pairwise agreement
    pw_fp_agreement = password.xnor(fingerprint)
    pw_token_agreement = password.xnor(token)
    fp_token_agreement = fingerprint.xnor(token)
    
    print(f"\nPairwise agreement probabilities:")
    print(f"  Password <-> Fingerprint: {pw_fp_agreement}")
    print(f"  Password <-> Token: {pw_token_agreement}")
    print(f"  Fingerprint <-> Token: {fp_token_agreement}")
    
    # All three agree if each pair agrees
    # This is an approximation for demonstration
    print(f"\nNote: XNOR shows how often factors give the same result.")
    print(f"High agreement between password and fingerprint ({pw_fp_agreement})")
    print(f"indicates reliable biometric authentication.")


def main():
    """Run all examples."""
    print("\n" + "=" * 60)
    print("XNOR OPERATOR DEMONSTRATIONS")
    print("Equivalence/Biconditional in FuzzyLang")
    print("=" * 60)
    
    sensor_redundancy_example()
    system_coherence_example()
    synchronized_clocks_example()
    security_validation_example()
    
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print("""
The XNOR operator (<->) tells us when two states have the same truth value:

1. TRUE <-> TRUE = TRUE      (both true)
2. FALSE <-> FALSE = TRUE    (both false)  
3. TRUE <-> FALSE = FALSE    (different)
4. PRO(n) <-> PRO(m) = PRO(p)  (probability of agreement)
5. LOOP(t) <-> LOOP(t) = TRUE  (if synchronized)

Key applications:
- Sensor validation: Detect when redundant sensors agree
- System coherence: Check if backup systems match primary
- Synchronization: Verify periodic systems are aligned
- Security: Validate multi-factor authentication consistency
""")


if __name__ == "__main__":
    main()
