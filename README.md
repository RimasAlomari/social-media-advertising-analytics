# Social Media Advertising Analytics

Which platform deserves the ad budget? This course project compares 300,000 ad campaigns on Facebook, Instagram, Pinterest and Twitter by return, clicks, conversion and cost.

**Course:** CCDS 431, Social Web Analytics, University of Jeddah
**Team:** Rimas Alomari, Hala Alfaqeer, Jori Alghamdi

## Findings

| Platform | Average ROI | Conversion rate | Average clicks | Average cost |
|---|---|---|---|---|
| Instagram | 4.01 | 0.08 | 20,177 | $7,726 |
| Twitter | 4.00 | 0.08 | 20,304 | $7,774 |
| Facebook | 3.99 | 0.08 | 20,226 | $7,745 |
| Pinterest | 0.72 | 0.08 | 11,917 | $7,770 |

- Pinterest returns far less than the other three for about the same cost. The other three are almost level.
- Spending more per campaign does not raise ROI: the average stays between 3.16 and 3.19 at every cost level.
- Differences between cities, languages, campaign goals and customer segments are very small.

![Platform comparison](charts/01_apps_platforms_layer.png)
![Platform and city score](charts/06_integrated_heatmap_platform_location.png)

The other charts are in [`charts`](charts).

## Limits

The figures are averages over one dataset and many are nearly identical, so small gaps should not be read as real advantages. The combined performance score weights ROI, conversion, clicks and engagement equally.

## Run it

The dataset, `Social_Media_Advertising.csv`, is not included because its redistribution licence has not been verified. Put your copy next to `analysis.py`, then:

```bash
pip install -r requirements.txt
python analysis.py
```
