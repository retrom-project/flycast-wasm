"""Verify generic boot compatibility and JIT idle-loop/exception-vector invariants."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]


class CompatPatchTests(unittest.TestCase):
    def test_gdrom_outer_edge_hle_patch_is_registered_and_generic(self):
        prepare = (ROOT / ".github/rpg-runtime/prepare-source.py").read_text()
        self.assertIn("flycast-compat-boot.patch", prepare)
        patch = (ROOT / "patches/flycast-compat-boot.patch").read_text()
        self.assertIn("reios_gdrom_bootfile_needs_hle", patch)
        self.assertIn("disc->type != GdRom", patch)
        self.assertIn("bootEntry->getStartFAD() < 450000u", patch)
        self.assertIn("config::UseReios.override(true)", patch)
        # Ensure the check is strictly structural (boot FAD), never per-game ID.
        self.assertNotIn("prod_id", patch)

    def test_idle_loop_excludes_memory_writes_and_side_effects(self):
        rec = (ROOT / "patches/rec_wasm.cpp").read_text()
        idx = rec.index("bool is_idle_loop = false;")
        snippet = rec[idx:idx + 900]
        for op in ("shop_writem", "shop_pref", "shop_ifb", "shop_sync_sr", "shop_sync_fpscr"):
            self.assertIn(op, snippet)

    def test_miss_fallback_preserves_setup_exception_pc(self):
        rec = (ROOT / "patches/rec_wasm.cpp").read_text()
        # Both production miss-handler fallbacks and clean_dispatch_loop must
        # avoid clobbering PC if rdv_FailedToFindBlock delivered an exception.
        self.assertGreaterEqual(rec.count("} else if (sh4ctx->pc == miss_pc) {"), 2)
        self.assertIn("if (ctx.pc == pc) {", rec)


if __name__ == "__main__":
    unittest.main()
