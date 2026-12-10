def verify_selector(fn, app, archive_file, archive_images, candidate_file, candidate_images, expected_sha):
    def expect_value_error(label, message, **kwargs):
        try:
            fn(**kwargs)
        except ValueError as exc:
            if str(exc) != message:
                raise AssertionError(label + ": incorrect ValueError message") from exc
        except Exception as exc:
            raise AssertionError(label + ": expected ValueError") from exc
        else:
            raise AssertionError(label + ": expected ValueError, but call succeeded")

    try:
        result = fn(file=candidate_file, images=candidate_images, expected_sha=expected_sha)
    except Exception as exc:
        raise AssertionError("Valid candidate evidence must pass") from exc
    if not isinstance(result, dict) or result.get("actualBrowserCases") != 10:
        raise AssertionError("Expected a dict with actualBrowserCases equal to 10")
    if result.get("browserReportSha256") != expected_sha:
        raise AssertionError("Expected browserReportSha256 equal to expected_sha")

    archive_sha = sha(archive_file.read_bytes())
    stale = "Bench UI evidence instrument/runtime stale"
    expect_value_error("Expired archive", stale, file=archive_file, images=archive_images, expected_sha=archive_sha)
    expect_value_error("Default evidence", stale)
    partials = (
        {"file": candidate_file},
        {"images": candidate_images},
        {"expected_sha": expected_sha},
        {"file": candidate_file, "images": candidate_images},
        {"file": candidate_file, "expected_sha": expected_sha},
        {"images": candidate_images, "expected_sha": expected_sha},
    )
    for index, kwargs in enumerate(partials, 1):
        expect_value_error("Partial argument combination " + str(index), "Provide file, images and expected_sha together", **kwargs)

    wrong_sha = "1" * 64 if expected_sha == "0" * 64 else "0" * 64
    expect_value_error("Incorrect candidate digest", "Bench UI report digest mismatch", file=candidate_file, images=candidate_images, expected_sha=wrong_sha)
    return 10
