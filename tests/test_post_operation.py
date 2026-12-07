# Copyright (c) 2019-2025, IRIS-HEP
# All rights reserved.
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions are met:
#
# * Redistributions of source code must retain the above copyright notice, this
#   list of conditions and the following disclaimer.
#
# * Redistributions in binary form must reproduce the above copyright notice,
#   this list of conditions and the following disclaimer in the documentation
#   and/or other materials provided with the distribution.
#
# * Neither the name of the copyright holder nor the names of its
#   contributors may be used to endorse or promote products derived from
#   this software without specific prior written permission.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
# AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
# IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
# DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE
# FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL
# DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR
# SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
# CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY,
# OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
# OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
import io
import os
import zipfile
from tempfile import TemporaryDirectory

from requests_toolbelt.multipart import decoder

from servicex_codegen import create_app
from servicex_codegen.code_generator import (GenerateCodeException,
                                             GeneratedFileResult)


def get_zipfile_data(zip_data: bytes):
    with zipfile.ZipFile(io.BytesIO(zip_data)) as thezip:
        for zipinfo in thezip.infolist():
            with thezip.open(zipinfo) as thefile:
                yield zipinfo.filename, thefile


def check_zip_file(zip_data: bytes, expected_file_count):
    names = []
    for name, data in get_zipfile_data(zip_data):
        names.append(name)
        print(name)
    assert len(names) == expected_file_count


class TestPostOperation:
    def test_post_good_query_with_params(self, mocker):
        """Produce code for a simple good query"""

        with TemporaryDirectory() as tempdir, \
                open(os.path.join(tempdir, "baz.txt"), 'w'), \
                open(os.path.join(tempdir, "foo.txt"), 'w'):

            mock_ast_translator = mocker.Mock()
            mock_ast_translator.generate_code = mocker.Mock(
                return_value=GeneratedFileResult(hash="1234", output_dir=tempdir)
            )

            config = {
                'TARGET_BACKEND': 'uproot',
                'TRANSFORMER_SCIENCE_IMAGE': "foo/bar:latest"
            }
            app = create_app(config, provided_translator=mock_ast_translator)
            client = app.test_client()

            print(app.config)

            select_stmt = "(call ResultTTree (call Select (call SelectMany (call EventDataset (list 'localds://did_01')"  # noqa: E501

            # Note we will ignore any image sent in the request!
            response = client.post("/servicex/generated-code", json={
                "transformer_image": "sslhep/servicex_func_adl_xaod_transformer:develop",
                "code": select_stmt
            })

        boundary = response.data[2:34].decode('utf-8')
        content_type = f"multipart/form-data; boundary={boundary}"
        decoder_parts = decoder.MultipartDecoder(response.data, content_type)

        transformer_image = str(decoder_parts.parts[0].content, 'utf-8')
        zip_file = decoder_parts.parts[3].content

        print("Transformer Image: ", transformer_image)
        print("Zip File: ", zip_file)

        assert response.status_code == 200
        assert transformer_image == 'foo/bar:latest'
        check_zip_file(zip_file, 2)
        # Capture the temporary directory that was generated
        cache_dir = mock_ast_translator.generate_code.call_args[1]['cache_path']
        mock_ast_translator.generate_code.assert_called_with(select_stmt,
                                                             cache_path=cache_dir)

    def test_post_good_query_without_params(self, mocker):
        """Produce code for a simple good query"""

        with TemporaryDirectory() as tempdir, \
                open(os.path.join(tempdir, "baz.txt"), 'w'), \
                open(os.path.join(tempdir, "foo.txt"), 'w'):

            mock_ast_translator = mocker.Mock()
            mock_ast_translator.generate_code = mocker.Mock(
                return_value=GeneratedFileResult(hash="1234", output_dir=tempdir)
            )

            config = {
                'TARGET_BACKEND': 'uproot',
                'TRANSFORMER_SCIENCE_IMAGE': 'sslhep/servicex_func_adl_xaod_transformer:develop',
            }

            app = create_app(config, provided_translator=mock_ast_translator)
            client = app.test_client()

            print(app.config)

            select_stmt = "(call ResultTTree (call Select (call SelectMany (call EventDataset (list 'localds://did_01')"  # noqa: E501

            response = client.post("/servicex/generated-code", json={
                "code": select_stmt
            })

            boundary = str(response.data[2:34], 'utf-8')
            content_type = f"multipart/form-data; boundary={boundary}"
            decoder_parts = decoder.MultipartDecoder(response.data, content_type)

            transformer_image = str(decoder_parts.parts[0].content, 'utf-8')
            zip_file = decoder_parts.parts[3].content

            print("Transformer Image: ", transformer_image)
            print("Zip File: ", zip_file)

        assert response.status_code == 200
        assert transformer_image == 'sslhep/servicex_func_adl_xaod_transformer:develop'
        check_zip_file(zip_file, 2)
        # Capture the temporary directory that was generated
        cache_dir = mock_ast_translator.generate_code.call_args[1]['cache_path']
        mock_ast_translator.generate_code.assert_called_with(select_stmt,
                                                             cache_path=cache_dir)

    def test_post_good_query_with_params_and_image(self, mocker):
        """Produce code for a simple good query"""

        with TemporaryDirectory() as tempdir, \
                open(os.path.join(tempdir, "baz.txt"), 'w'), \
                open(os.path.join(tempdir, "foo.txt"), 'w'):

            mock_ast_translator = mocker.Mock()
            mock_ast_translator.generate_code = mocker.Mock(
                return_value=GeneratedFileResult(hash="1234", output_dir=tempdir,
                                                 image='sslhep/servicex_func_adl_xaod_transformer:develop')
            )

            config = {
                'TARGET_BACKEND': 'uproot',
                'TRANSFORMER_SCIENCE_IMAGE': "foo/bar:latest"
            }
            app = create_app(config, provided_translator=mock_ast_translator)
            client = app.test_client()

            print(app.config)

            select_stmt = "(call ResultTTree (call Select (call SelectMany (call EventDataset (list 'localds://did_01')"  # noqa: E501

            response = client.post("/servicex/generated-code", json={
                "code": select_stmt
            })

        boundary = response.data[2:34].decode('utf-8')
        content_type = f"multipart/form-data; boundary={boundary}"
        decoder_parts = decoder.MultipartDecoder(response.data, content_type)

        transformer_image = str(decoder_parts.parts[0].content, 'utf-8')
        zip_file = decoder_parts.parts[3].content

        print("Transformer Image: ", transformer_image)
        print("Zip File: ", zip_file)

        assert response.status_code == 200
        assert transformer_image == 'sslhep/servicex_func_adl_xaod_transformer:develop'
        check_zip_file(zip_file, 2)
        # Capture the temporary directory that was generated
        cache_dir = mock_ast_translator.generate_code.call_args[1]['cache_path']
        mock_ast_translator.generate_code.assert_called_with(select_stmt,
                                                             cache_path=cache_dir)

    def test_post_codegen_error_query(self, mocker):
        """Post a query with a code-gen level error"""
        mock_ast_translator = mocker.Mock()
        mock_ast_translator.generate_code = \
            mocker.Mock(side_effect=GenerateCodeException("This is an expected exception"))

        config = {
            'TARGET_BACKEND': 'uproot'
        }
        app = create_app(config, provided_translator=mock_ast_translator)
        client = app.test_client()
        select_stmt = "(call ResultTTree (call Select (call SelectMany (call EventDataset (list 'localds://did_01')"  # noqa: E501

        response = client.post("/servicex/generated-code", data=select_stmt)

        assert response.status_code == 500
        assert 'Message' in response.json


SELECT_STMT = "(call ResultTTree (call Select (call EventDataset (list 'localds://did_01'))))"
REQUEST_ID = "0b2ad0c8-4e0e-4b5e-9d0c-6f4d8f3a1e2b"


def _volume_app(mocker, code_dir, root):
    """An app whose translator 'generates' the files in code_dir, writing to root."""
    mock_ast_translator = mocker.Mock()
    mock_ast_translator.generate_code = mocker.Mock(
        return_value=GeneratedFileResult(hash="1234", output_dir=str(code_dir))
    )
    config = {
        'TARGET_BACKEND': 'uproot',
        'TRANSFORMER_SCIENCE_IMAGE': "foo/bar:latest",
        'GENERATED_CODE_ROOT': str(root) if root else None,
    }
    return create_app(config, provided_translator=mock_ast_translator).test_client()


def _parts(response):
    boundary = response.data[2:34].decode('utf-8')
    content_type = f"multipart/form-data; boundary={boundary}"
    return decoder.MultipartDecoder(response.data, content_type).parts


def _generated(tmp_path):
    code_dir = tmp_path / "out"
    (code_dir / "sub").mkdir(parents=True)
    (code_dir / "transform_single_file.py").write_text("print('hi')")
    (code_dir / "sub" / "helper.py").write_text("x = 1")
    root = tmp_path / "root"
    root.mkdir()
    return code_dir, root


class TestGeneratedCodeVolume:
    def test_writes_the_code_for_the_request(self, mocker, tmp_path):
        code_dir, root = _generated(tmp_path)
        client = _volume_app(mocker, code_dir, root)

        response = client.post("/servicex/generated-code",
                               json={"code": SELECT_STMT, "request_id": REQUEST_ID})

        assert response.status_code == 200
        parts = _parts(response)
        # No zip in the response: image, language and command only
        assert len(parts) == 3
        assert parts[0].text == "foo/bar:latest"

        request_dir = root / REQUEST_ID
        # Flat, as in the zip and the ConfigMap before it
        assert sorted(p.name for p in (request_dir / "generated").iterdir()) == \
            ["helper.py", "transform_single_file.py"]
        assert (request_dir / "generated" / "helper.py").read_text() == "x = 1"
        assert (request_dir / "generated" / "helper.py").stat().st_mode & 0o777 == 0o644
        assert (request_dir / "generated").stat().st_mode & 0o777 == 0o755
        check_zip_file((request_dir / "generated.zip").read_bytes(), 2)
        # Nothing half-written is left behind
        assert [p.name for p in root.iterdir()] == [REQUEST_ID]

    def test_a_repost_replaces_the_code(self, mocker, tmp_path):
        code_dir, root = _generated(tmp_path)
        stale = root / REQUEST_ID / "generated"
        stale.mkdir(parents=True)
        (stale / "stale.py").write_text("old")
        client = _volume_app(mocker, code_dir, root)

        response = client.post("/servicex/generated-code",
                               json={"code": SELECT_STMT, "request_id": REQUEST_ID})

        assert response.status_code == 200
        assert not (stale / "stale.py").exists()
        assert (stale / "transform_single_file.py").exists()

    def test_a_request_id_that_leaves_the_root_is_refused(self, mocker, tmp_path):
        code_dir, root = _generated(tmp_path)
        client = _volume_app(mocker, code_dir, root)

        response = client.post("/servicex/generated-code",
                               json={"code": SELECT_STMT, "request_id": "../escape"})

        assert response.status_code == 400
        assert "Invalid request_id" in response.json['Message']
        assert list(root.iterdir()) == []
        assert not (tmp_path / "escape").exists()

    def test_a_request_id_without_a_root_is_an_error(self, mocker, tmp_path):
        code_dir, _ = _generated(tmp_path)
        client = _volume_app(mocker, code_dir, None)

        response = client.post("/servicex/generated-code",
                               json={"code": SELECT_STMT, "request_id": REQUEST_ID})

        assert response.status_code == 500
        assert "GENERATED_CODE_ROOT" in response.json['Message']

    def test_without_a_request_id_the_zip_is_returned(self, mocker, tmp_path):
        code_dir, root = _generated(tmp_path)
        client = _volume_app(mocker, code_dir, root)

        response = client.post("/servicex/generated-code", json={"code": SELECT_STMT})

        assert response.status_code == 200
        parts = _parts(response)
        assert len(parts) == 4
        check_zip_file(parts[3].content, 2)
        assert list(root.iterdir()) == []
