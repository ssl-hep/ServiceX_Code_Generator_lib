<!-- @format -->

# ServiceX Code Generator Library

This library provides common code for creating Code Generator services for
ServiceX.

## The `POST /servicex/generated-code` endpoint

The body is JSON:

- `code`: the query to translate.
- `request_id` (optional): the ServiceX request the code is for.

With a `request_id`, the generator writes the code to a shared volume, for the
transformers to mount, and the multipart response has three parts:
`transformer_image`, `language` and `command`. The code is written as

```
$GENERATED_CODE_ROOT/<request_id>/
    generated/        # the generated files, flat
    generated.zip     # the same files, zipped
```

It is written to a temporary directory next to it and renamed into place, so a
reader never sees half of it. Posting the same `request_id` again replaces it. A
`request_id` may contain only letters, digits, `-` and `_`; anything else gets a
400.

Without a `request_id`, nothing is written and the response has a fourth part,
`zip_data`, holding the zip, as before.

## Configuration

| Environment variable | Meaning |
|---|---|
| `TRANSFORMER_SCIENCE_IMAGE` | Image returned when the generator names none |
| `GENERATED_CODE_ROOT` | Mount point of the shared generated-code volume. Required when requests carry a `request_id` |
| `CODEGEN_CONFIG_FILE` | Optional Flask config file |
