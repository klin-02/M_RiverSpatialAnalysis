import geopandas as gp
import matplotlib
from matplotlib import pyplot as plt


def main():
    farmland_codes = [ "540", "541", "549", "550", "551", "559", "580", "581", "589" ]

    taxlots_path = r"Taxlots.zip"
    watershed_path = r"WatershedCatchmentAreas.geojson"

    taxlots_gdf = gp.read_file(taxlots_path)
    watershed_gdf = gp.read_file(watershed_path)

    taxlots_gdf = taxlots_gdf.to_crs(epsg=2913)
    watershed_gdf = watershed_gdf.to_crs(epsg=2913)

    #Print out watershed catchment areas (ha) for each site 
    print(watershed_gdf.geometry.area * 0.0000092903)
    print(watershed_gdf["siteName"])

    taxlots_gdf = taxlots_gdf[["geometry", "PROP_CODE"]]

    #Get only farmland plots
    taxlots_gdf = taxlots_gdf[(taxlots_gdf["PROP_CODE"].isin(farmland_codes))]
    print(taxlots_gdf.head)

    #Find area of every plot
    taxlots_gdf["plot area (ha)"] = taxlots_gdf.geometry.area * 0.0000092903

    #Turn into centroid points
    taxlots_gdf = taxlots_gdf.set_geometry(taxlots_gdf.geometry.centroid)

    ax = watershed_gdf.plot(color="orange")
    taxlots_gdf.plot(color="green", ax=ax)
    
    #Find the farmland plots within each catchment area
    joined_data = watershed_gdf.sjoin(taxlots_gdf)
    joined_data = joined_data.drop(["index_right", "PROP_CODE"], axis=1)

    #Aggregate the total farmland area for each catchment area 
    agg_func = {
        "plot area (ha)": "sum",
        "siteID": "first",
        "siteName": "first",
        "geometry": "first"
        }
    
    joined_data = joined_data.groupby("siteID", as_index=False).agg(agg_func)

    #Back to gdf
    joined_data = gp.GeoDataFrame(joined_data)

    #Rename the plot area (ha) column to something more meaningful
    joined_data["total farmland area (ha)"] = joined_data["plot area (ha)"]

    #Calculate the percent farmland coverage - don't forget ft^2 to ha conversion!
    joined_data["percent farmland coverage"] = joined_data["total farmland area (ha)"] / (joined_data.geometry.area * 0.0000092903)

    joined_data = joined_data[["percent farmland coverage", "total farmland area (ha)", "siteID", "siteName", "geometry"]]

    joined_data = joined_data.set_crs(epsg=2913, allow_override=True)
    joined_data = joined_data.to_crs(epsg=4326)
    joined_data.to_file("WatershedCorrelations.geojson", driver="GeoJSON")

    joined_data.plot(x="siteName", y="percent farmland coverage", kind="bar")
    plt.xlabel("Testing Site")
    plt.ylabel("Farmland Coverage (%)")
    plt.title("Molalla-Pudding Watershed Farmland Coverages")
    plt.show()

    joined_data.plot(x="siteName", y="total farmland area (ha)", kind="bar")
    plt.xlabel("Testing Site")
    plt.ylabel("Total Farmland Area (ha)")
    plt.title("Molalla-Pudding Watershed Farmland Areas")
    plt.show()

    input("Press enter to continue...")

if (__name__ == "__main__"):
    matplotlib.use("qt5agg",force=True)
    main()
