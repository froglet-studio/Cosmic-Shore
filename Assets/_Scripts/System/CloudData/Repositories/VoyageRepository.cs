namespace CosmicShore.Core
{
    /// <summary>Repository for the account's galaxy. Cloud key: "VOYAGE_STATE".</summary>
    public sealed class VoyageRepository : CloudDataRepository<VoyageCloudData>
    {
        public override string CloudKey => UGSKeys.VoyageState;

        public VoyageRepository(ICloudSaveProvider provider) : base(provider) { }

        protected override void OnAfterLoad(VoyageCloudData data) => data.StateJson ??= "";
    }
}
