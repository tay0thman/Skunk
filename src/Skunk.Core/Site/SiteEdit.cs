using System;
using System.Linq;
using Rhino;
using Skunk.Elements;

namespace Skunk.Site
{
    /// <summary>
    /// An edit from the Location dialog: only the values the user changed (null keeps what the model holds, at full
    /// precision - the dialog's text is rounded to the display precision, so reading back a field nobody touched would
    /// move the site). Applied in one order: adopt a newly chosen named CPlane, then the survey point's shared
    /// coordinates, then true north (about <see cref="Pivot"/>), then the project base point's shared coordinates in the
    /// system the steps before left.
    /// </summary>
    public sealed class SiteEdit
    {
        /// <summary>Another named CPlane for the project base point / the survey point; adopted when it exists.</summary>
        public string PbpCPlane, SpCPlane;
        public double? SpNorth, SpEast, SpElevation;
        public bool? SpClipped;
        /// <summary>Angle from project north to true north, degrees clockwise.</summary>
        public double? AngleToTrueNorth;
        public RotationPivot Pivot = RotationPivot.ProjectBasePoint;
        public double? PbpNorth, PbpEast, PbpElevation;

        public bool IsEmpty =>
            PbpCPlane == null && SpCPlane == null && SpNorth == null && SpEast == null && SpElevation == null && SpClipped == null &&
            AngleToTrueNorth == null && PbpNorth == null && PbpEast == null && PbpElevation == null;

        /// <summary>Why this edit cannot be applied, or null.</summary>
        public string Problem(RhinoDoc doc, SiteData current)
        {
            string pbp = (PbpCPlane ?? current.PbpCPlane ?? "").Trim(), sp = (SpCPlane ?? current.SpCPlane ?? "").Trim();
            // Rhino keeps named CPlanes by name: two systems on one name would overwrite each other
            if (string.Equals(pbp, sp, StringComparison.OrdinalIgnoreCase))
                return "The project base point and the survey point need two different named CPlanes (both are '" + pbp + "').";
            var levelPlanes = LevelElement.All(doc).Select(l => l.Data?.CPlane).Where(n => !string.IsNullOrEmpty(n));
            foreach (var chosen in new[] { PbpCPlane, SpCPlane })
            {
                string name = chosen?.Trim();
                if (!string.IsNullOrEmpty(name) && levelPlanes.Any(n => string.Equals(n, name, StringComparison.OrdinalIgnoreCase)))
                    return "'" + name + "' is a level's named CPlane: the level moves it. Choose another named CPlane.";
            }
            return null;
        }

        /// <summary>Apply to the site (the caller saves it).</summary>
        public void ApplyTo(RhinoDoc doc, SiteModel site)
        {
            if (SpCPlane != null && SpCPlane != site.Data.SpCPlane)
            {
                site.Data.SpCPlane = SpCPlane;
                if (NamedPlanes.TryGet(doc, SpCPlane, out var p))
                    site.Survey = SiteModel.Horizontal(p);
            }
            if (PbpCPlane != null && PbpCPlane != site.Data.PbpCPlane)
            {
                site.Data.PbpCPlane = PbpCPlane;
                if (NamedPlanes.TryGet(doc, PbpCPlane, out var p))
                    site.Project = SiteModel.Horizontal(p);
            }
            if (SpNorth.HasValue)
                site.Data.SpNorth = SpNorth.Value;
            if (SpEast.HasValue)
                site.Data.SpEast = SpEast.Value;
            if (SpElevation.HasValue)
                site.Data.SpElevation = SpElevation.Value;
            if (SpClipped.HasValue)
                site.Data.SpClipped = SpClipped.Value;
            if (AngleToTrueNorth.HasValue && Math.Abs(site.AngleToTrueNorthDegrees - AngleToTrueNorth.Value) > 1e-9)
                site.SetAngleToTrueNorth(AngleToTrueNorth.Value, Pivot);
            if (PbpNorth.HasValue || PbpEast.HasValue || PbpElevation.HasValue)
            {
                var now = site.ProjectBasePointShared;
                site.SetProjectBasePointShared(PbpEast ?? now.X, PbpNorth ?? now.Y, PbpElevation ?? now.Z);
            }
        }
    }
}
