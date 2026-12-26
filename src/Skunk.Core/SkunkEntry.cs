using Rhino;
using Rhino.Commands;
using Skunk.Commands;

namespace Skunk
{
    /// <summary>
    /// Entry points of the commands: each command class (src/Skunk/Commands.g.cs, generated from tools/commands.json)
    /// calls the method with its name.
    /// Every entry point starts the Skunk event service first (it keeps levels and spots parametric).
    /// </summary>
    public static class SkunkEntry
    {
        // Architecture > Datum
        public static Result SkLevel(RhinoDoc doc, RunMode mode) => Kit.Run(doc, mode, "SkLevel", DatumCommands.Level);
        public static Result SkLevels(RhinoDoc doc, RunMode mode) => Kit.Run(doc, mode, "SkLevels", DatumCommands.Levels);
        public static Result SkDatumBox(RhinoDoc doc, RunMode mode) => Kit.Run(doc, mode, "SkDatumBox", DatumCommands.DatumBox);
        public static Result SkGrid(RhinoDoc doc, RunMode mode) => Kit.Run(doc, mode, "SkGrid", DatumCommands.Grid);
        public static Result SkRenumberGrids(RhinoDoc doc, RunMode mode) => Kit.Run(doc, mode, "SkRenumberGrids", DatumCommands.RenumberGrids);
        public static Result SkGridBubbles(RhinoDoc doc, RunMode mode) => Kit.Run(doc, mode, "SkGridBubbles", DatumCommands.GridBubbles);
        public static Result SkGoToLevel(RhinoDoc doc, RunMode mode) => Kit.Run(doc, mode, "SkGoToLevel", DatumCommands.GoToLevel);
        public static Result SkAttachToLevel(RhinoDoc doc, RunMode mode) => Kit.Run(doc, mode, "SkAttachToLevel", DatumCommands.Attach);
        public static Result SkDetachFromLevel(RhinoDoc doc, RunMode mode) => Kit.Run(doc, mode, "SkDetachFromLevel", DatumCommands.Detach);

        // Annotate > Dimension
        public static Result SkSpotElevation(RhinoDoc doc, RunMode mode) => Kit.Run(doc, mode, "SkSpotElevation", AnnotateCommands.SpotElevation);
        public static Result SkSpotCoordinate(RhinoDoc doc, RunMode mode) => Kit.Run(doc, mode, "SkSpotCoordinate", AnnotateCommands.SpotCoordinate);
        public static Result SkSpotSlope(RhinoDoc doc, RunMode mode) => Kit.Run(doc, mode, "SkSpotSlope", AnnotateCommands.SpotSlope);
        public static Result SkNorthArrow(RhinoDoc doc, RunMode mode) => Kit.Run(doc, mode, "SkNorthArrow", AnnotateCommands.NorthArrow);
        public static Result SkEditType(RhinoDoc doc, RunMode mode) => Kit.Run(doc, mode, "SkEditType", AnnotateCommands.EditType);
        public static Result SkProperties(RhinoDoc doc, RunMode mode) => Kit.Run(doc, mode, "SkProperties", AnnotateCommands.Properties);

        // Manage > Project Location / Coordinates / Position
        public static Result SkLocation(RhinoDoc doc, RunMode mode) => Kit.Run(doc, mode, "SkLocation", ManageCommands.Location);
        public static Result SkProjectBasePoint(RhinoDoc doc, RunMode mode) => Kit.Run(doc, mode, "SkProjectBasePoint", ManageCommands.ProjectBasePoint);
        public static Result SkSurveyPoint(RhinoDoc doc, RunMode mode) => Kit.Run(doc, mode, "SkSurveyPoint", ManageCommands.SurveyPoint);
        public static Result SkSpecifyCoordinates(RhinoDoc doc, RunMode mode) => Kit.Run(doc, mode, "SkSpecifyCoordinates", ManageCommands.SpecifyCoordinates);
        public static Result SkReportCoordinates(RhinoDoc doc, RunMode mode) => Kit.Run(doc, mode, "SkReportCoordinates", ManageCommands.ReportCoordinates);
        public static Result SkImportSharedCoordinates(RhinoDoc doc, RunMode mode) => Kit.Run(doc, mode, "SkImportSharedCoordinates", ManageCommands.ImportSharedCoordinates);
        public static Result SkRotateTrueNorth(RhinoDoc doc, RunMode mode) => Kit.Run(doc, mode, "SkRotateTrueNorth", ManageCommands.RotateTrueNorth);
        public static Result SkRotateProjectNorth(RhinoDoc doc, RunMode mode) => Kit.Run(doc, mode, "SkRotateProjectNorth", ManageCommands.RotateProjectNorth);
        public static Result SkUpdate(RhinoDoc doc, RunMode mode) => Kit.Run(doc, mode, "SkUpdate", ManageCommands.Update);
        public static Result SkSettings(RhinoDoc doc, RunMode mode) => Kit.Run(doc, mode, "SkSettings", ManageCommands.Settings);
        public static Result Skunk(RhinoDoc doc, RunMode mode) => Kit.Run(doc, mode, "Skunk", ManageCommands.Start);
        public static Result SkAbout(RhinoDoc doc, RunMode mode) => Kit.Run(doc, mode, "SkAbout", ManageCommands.About);

        // View
        public static Result SkOrientView(RhinoDoc doc, RunMode mode) => Kit.Run(doc, mode, "SkOrientView", ManageCommands.OrientView);
        public static Result SkShowSite(RhinoDoc doc, RunMode mode) => Kit.Run(doc, mode, "SkShowSite", ManageCommands.ShowSite);
    }
}
