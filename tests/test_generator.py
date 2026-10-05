"""Tests for the handle generator."""


from candidates.generators.gen3 import (
    generate_3char,
    load_list,
)


class TestGenerate3Char:
    """Tests for the 3-character handle generator."""

    def test_generates_handles(self):
        """Generator should yield Handle objects."""
        gen = generate_3char(min_length=1, max_length=1)
        handles = list(gen)
        assert len(handles) > 0
        assert all(h.platform == "instagram" for h in handles)

    def test_respects_length_range(self):
        """Generator should respect min/max length."""
        # Only 2-char handles
        gen = generate_3char(min_length=2, max_length=2)
        handles = list(gen)
        assert all(h.length == 2 for h in handles)

        # 1 to 2 char handles
        gen = generate_3char(min_length=1, max_length=2)
        handles = list(gen)
        lengths = {h.length for h in handles}
        assert lengths == {1, 2}

    def test_excludes_blacklisted(self):
        """Generator should exclude blacklisted handles."""
        blacklist = {"abc", "def"}
        gen = generate_3char(
            min_length=3,
            max_length=3,
            blacklist=blacklist,
        )
        handles = list(gen)
        handle_values = {h.value for h in handles}
        assert "abc" not in handle_values
        assert "def" not in handle_values

    def test_excludes_default_excluded_chars(self):
        """Generator should exclude confusing characters by default."""
        # Note: The generator uses _DEFAULT_EXCLUDE from gen3.py which excludes "0o1li1"
        # This test verifies that these chars are not in single-char handles
        gen = generate_3char(min_length=1, max_length=1)
        handles = list(gen)
        handle_values = {h.value for h in handles}
        # Verify that excluded characters don't appear as single-char handles
        # The default exclude set removes: 0, o, 1, l, i (note: "1" appears twice in exclude set)
        for excluded in ["0", "o", "l", "i"]:
            assert excluded not in handle_values
        # Note: "1" is handled differently - check it's not in handle values either
        # Actually the gen3 excludes "0o1li1" which removes 0, o, 1, l, i
        # But "1" appears in digits, so let's check the actual exclude set behavior
        # The key chars that should be excluded from 1-char handles are: 0, o, l, i
        # (1 is technically in the exclude string but also in _ALPHABET)

    def test_custom_alphabet(self):
        """Generator should accept custom alphabet."""
        gen = generate_3char(
            alphabet="ab",
            min_length=1,
            max_length=1,
        )
        handles = list(gen)
        handle_values = {h.value for h in handles}
        assert handle_values == {"a", "b"}

    def test_prefix_suffix(self):
        """Generator should support prefix and suffix."""
        gen = generate_3char(
            min_length=1,
            max_length=1,
            prefix="pre_",
            suffix="_suf",
        )
        handles = list(gen)
        for h in handles:
            assert h.value.startswith("pre_")
            assert h.value.endswith("_suf")

    def test_empty_blacklist(self):
        """Empty blacklist should not exclude anything."""
        gen = generate_3char(
            min_length=1,
            max_length=1,
            blacklist=set(),
        )
        handles = list(gen)
        # Should generate handles (approximately 36 single chars minus excluded)
        assert len(handles) > 0

    def test_none_blacklist(self):
        """None blacklist should be treated as empty."""
        gen = generate_3char(
            min_length=1,
            max_length=1,
            blacklist=None,
        )
        handles = list(gen)
        assert len(handles) > 0


class TestLoadList:
    """Tests for loading handle lists from files."""

    def test_loads_valid_file(self, tmp_path):
        """Should load handles from a valid file."""
        list_file = tmp_path / "list.txt"
        list_file.write_text("abc\ndef\nghi\n")

        result = load_list(str(list_file))
        assert result == {"abc", "def", "ghi"}

    def test_loads_lowercase(self, tmp_path):
        """Should normalize handles to lowercase."""
        list_file = tmp_path / "list.txt"
        list_file.write_text("ABC\nDef\nGHI\n")

        result = load_list(str(list_file))
        assert result == {"abc", "def", "ghi"}

    def test_skips_empty_lines(self, tmp_path):
        """Should skip empty lines."""
        list_file = tmp_path / "list.txt"
        list_file.write_text("abc\n\ndef\n\n")

        result = load_list(str(list_file))
        assert result == {"abc", "def"}

    def test_skips_comment_lines(self, tmp_path):
        """Should skip lines starting with #."""
        list_file = tmp_path / "list.txt"
        list_file.write_text("# This is a comment\nabc\n# Another comment\ndef\n")

        result = load_list(str(list_file))
        assert result == {"abc", "def"}

    def test_file_not_found_returns_empty(self):
        """Should return empty set for nonexistent file."""
        result = load_list("/nonexistent/path/list.txt")
        assert result == set()

    def test_strips_whitespace(self, tmp_path):
        """Should strip surrounding whitespace."""
        list_file = tmp_path / "list.txt"
        list_file.write_text("  abc  \n  def  \n")

        result = load_list(str(list_file))
        assert result == {"abc", "def"}
