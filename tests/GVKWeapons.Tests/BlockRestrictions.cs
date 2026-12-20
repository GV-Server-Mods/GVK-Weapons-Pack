using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.RegularExpressions;
using System.Xml.Linq;

namespace GVKWeapons.Tests
{
    /// <summary>
    /// Verifies hub GVK-Settings#778: GVK_Weapons ships no Block Restrictions defaults and GVK_Settings owns every weapon row.
    /// </summary>
    public class BlockRestrictions
    {
        static readonly string[] RemovedSubtypes = { "HarbingerTurret", "GVK_AvengerGatlingTurret_NPC" };
        static readonly string[] RemovedBlockIds =
        {
            "MyObjectBuilder_ConveyorSorter/HarbingerTurret",
            "MyObjectBuilder_LargeGatlingTurret/GVK_AvengerGatlingTurret_NPC",
        };

        /// <summary>
        /// Ensures no Block Restrictions file or EntityComponent defaults are re-added to GVK_Weapons.
        /// </summary>
        [Fact]
        public void No_BlockRestrictions_file_or_defaults_in_GVK_Weapons()
        {
            var contentDir = Path.Combine(ModRoot(), "Content");
            var matchingFiles = Directory.EnumerateFiles(contentDir, "*", SearchOption.AllDirectories)
                .Where(p => Path.GetFileName(p).Contains("BlockRestrictions", StringComparison.OrdinalIgnoreCase))
                .Select(p => Path.GetRelativePath(ModRoot(), p))
                .ToList();
            Assert.Empty(matchingFiles);

            var dataDir = Path.Combine(contentDir, "Data");
            var offenders = new List<string>();
            foreach (var file in Directory.EnumerateFiles(dataDir, "*.sbc", SearchOption.AllDirectories))
            {
                var doc = XDocument.Load(file);
                foreach (var ec in doc.Descendants("EntityComponent"))
                {
                    var subtype = ec.Element("Id")?.Element("SubtypeId")?.Value?.Trim() ?? string.Empty;
                    var desc = ec.Element("Description")?.Value ?? string.Empty;
                    if (subtype.StartsWith("BlockRestrictions_", StringComparison.OrdinalIgnoreCase)
                        || desc.Contains("[DefaultSettings", StringComparison.OrdinalIgnoreCase))
                    {
                        offenders.Add($"{Path.GetRelativePath(ModRoot(), file)} ({subtype})");
                    }
                }
            }

            Assert.Empty(offenders);
        }

        /// <summary>
        /// Ensures every active NPC weapon block and the player Hydra have their Block Restrictions rows in GVK_Settings.
        /// </summary>
        [Fact]
        public void Every_NPC_weapon_block_has_a_player_ban_row_in_GVK_Settings()
        {
            var blocks = ActiveCubeBlocks(ModRoot());
            var npcBlocks = blocks.Where(b => b.SubtypeId.EndsWith("_NPC", StringComparison.Ordinal)).ToList();
            Assert.NotEmpty(npcBlocks);

            // Block Restrictions defaults for all GVK weapons live in GVK_Settings (hub GVK-Settings#778).
            var rows = LoadGvkSettingsRestrictions();
            Assert.NotEmpty(rows);

            var missingOrWrong = new List<string>();
            foreach (var block in npcBlocks)
            {
                if (!rows.TryGetValue(block.FullId, out var row))
                    missingOrWrong.Add($"{block.FullId}: missing from BlockRestrictions_GVK.sbc");
                else if (!row.AllowedForNpc || row.AllowedForPlayer)
                    missingOrWrong.Add($"{block.FullId}: AllowedForNPC={row.AllowedForNpc}, AllowedForPlayer={row.AllowedForPlayer}");
            }

            Assert.Empty(missingOrWrong);

            const string hydraId = "MyObjectBuilder_ConveyorSorter/ARYXHydraTurret";
            Assert.True(rows.TryGetValue(hydraId, out var hydraRow), $"{hydraId}: missing from BlockRestrictions_GVK.sbc");
            Assert.True(hydraRow.AllowedForPlayer && !hydraRow.AllowedForNpc,
                $"{hydraId}: AllowedForPlayer={hydraRow.AllowedForPlayer}, AllowedForNPC={hydraRow.AllowedForNpc}");
        }

        /// <summary>
        /// Ensures the two removed blocks dropped with BlockRestrictions_GVKWeapons.sbc stay absent from both mods.
        /// </summary>
        [Fact]
        public void Removed_blocks_from_hub_778_are_absent_from_GVK_Weapons_and_GVK_Settings()
        {
            var activeSubtypes = ActiveCubeBlocks(ModRoot()).Select(b => b.SubtypeId).ToHashSet(StringComparer.Ordinal);
            foreach (var subtype in RemovedSubtypes)
                Assert.DoesNotContain(subtype, activeSubtypes);

            var mountedSubtypes = Defs.Weapons
                .SelectMany(w => w.Assignments.MountPoints)
                .Select(m => m.SubtypeId)
                .ToHashSet(StringComparer.Ordinal);
            foreach (var subtype in RemovedSubtypes)
                Assert.DoesNotContain(subtype, mountedSubtypes);

            var rows = LoadGvkSettingsRestrictions();
            foreach (var blockId in RemovedBlockIds)
                Assert.False(rows.ContainsKey(blockId), $"{blockId} should not exist in BlockRestrictions_GVK.sbc");
        }

        static string ModRoot()
        {
            var env = Environment.GetEnvironmentVariable("GVK_WEAPONS_ROOT");
            if (!string.IsNullOrWhiteSpace(env))
                return env;

            var dir = new DirectoryInfo(AppContext.BaseDirectory);
            while (dir != null)
            {
                if (File.Exists(Path.Combine(dir.FullName, "GVK_Weapons.csproj")))
                    return dir.FullName;
                dir = dir.Parent;
            }

            throw new DirectoryNotFoundException("Could not locate GVK_Weapons root containing GVK_Weapons.csproj.");
        }

        static string GvkSettingsRestrictionsPath()
        {
            var env = Environment.GetEnvironmentVariable("GVK_SETTINGS_ROOT");
            var candidates = new List<string>();
            if (!string.IsNullOrWhiteSpace(env))
                candidates.Add(env);
            candidates.Add(@"C:\Users\blayl\source\repos\MDK2 Mods\GVK_Settings");
            candidates.Add(Path.GetFullPath(Path.Combine(ModRoot(), "..", "..", "..", "..", "source", "repos", "MDK2 Mods", "GVK_Settings")));

            foreach (var root in candidates)
            {
                var path = Path.Combine(root, "Content", "Data", "BlockRestrictions_GVK.sbc");
                if (File.Exists(path))
                    return path;
            }

            throw new FileNotFoundException(
                $"Could not locate GVK_Settings BlockRestrictions_GVK.sbc (checked: {string.Join(", ", candidates)}).");
        }

        static List<(string FullId, string SubtypeId)> ActiveCubeBlocks(string modRoot)
        {
            var dir = Path.Combine(modRoot, "Content", "Data", "CubeBlocks");
            var results = new List<(string FullId, string SubtypeId)>();
            foreach (var file in Directory.EnumerateFiles(dir, "*.sbc").OrderBy(p => p, StringComparer.OrdinalIgnoreCase))
            {
                var doc = XDocument.Load(file);
                foreach (var def in doc.Descendants("Definition"))
                {
                    if (string.Equals(def.Attribute("Enabled")?.Value?.Trim(), "false", StringComparison.OrdinalIgnoreCase))
                        continue;
                    if (string.Equals(def.Element("Enabled")?.Value?.Trim(), "false", StringComparison.OrdinalIgnoreCase))
                        continue;

                    var id = def.Element("Id");
                    var typeId = id?.Element("TypeId")?.Value?.Trim();
                    var subtypeId = id?.Element("SubtypeId")?.Value?.Trim();
                    if (string.IsNullOrEmpty(typeId) || string.IsNullOrEmpty(subtypeId))
                        continue;

                    if (!typeId.StartsWith("MyObjectBuilder_", StringComparison.Ordinal))
                        typeId = "MyObjectBuilder_" + typeId;

                    results.Add(($"{typeId}/{subtypeId}", subtypeId));
                }
            }

            return results;
        }

        static Dictionary<string, (bool AllowedForNpc, bool AllowedForPlayer)> LoadGvkSettingsRestrictions()
        {
            var doc = XDocument.Load(GvkSettingsRestrictionsPath());
            var rows = new Dictionary<string, (bool AllowedForNpc, bool AllowedForPlayer)>(StringComparer.Ordinal);
            foreach (var ec in doc.Descendants("EntityComponent"))
            {
                var raw = ec.Element("Description")?.Value;
                if (string.IsNullOrWhiteSpace(raw) || !raw.Contains("[DefaultSettings", StringComparison.OrdinalIgnoreCase))
                    continue;

                var innerXml = Regex.Replace(raw.Replace('[', '<').Replace(']', '>'), @"<\?xml[^?]*\?>", string.Empty).Trim();
                var innerDoc = XDocument.Parse(innerXml);
                foreach (var setting in innerDoc.Descendants("DefaultSetting"))
                {
                    var type = setting.Element("Type")?.Value?.Trim();
                    if (string.IsNullOrEmpty(type))
                        continue;

                    var allowNpc = string.Equals(setting.Element("AllowedForNPC")?.Value?.Trim(), "true", StringComparison.OrdinalIgnoreCase);
                    var allowPlayer = string.Equals(setting.Element("AllowedForPlayer")?.Value?.Trim(), "true", StringComparison.OrdinalIgnoreCase);
                    rows[type] = (allowNpc, allowPlayer);
                }
            }

            return rows;
        }
    }
}
