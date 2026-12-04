from citation_utils import validate_citations



# Test report
sample_report = """
Earthquakes are measured using seismographs [Source 1].
Scientists use moment magnitude 【Source 2】.
This claim has an invalid reference 【Source 9】.
"""

report, valid, invalid = validate_citations(sample_report, 6)

print("VALID CITATIONS:", sorted(valid))
print("INVALID CITATIONS:", sorted(invalid))
print("\nVALIDATED REPORT:")
print(report)


# Test 2: No citations
print("\nTEST 2: NO CITATIONS")
report2, valid2, invalid2 = validate_citations(
    "Earthquakes produce seismic waves.",
    6
)
print("Valid:", sorted(valid2))
print("Invalid:", sorted(invalid2))

# Test 3: Only invalid citations
print("\nTEST 3: ONLY INVALID CITATIONS")
report3, valid3, invalid3 = validate_citations(
    "Example 【Source 9】 and [Source 10].",
    6
)
print("Valid:", sorted(valid3))
print("Invalid:", sorted(invalid3))
print("Report:", report3)