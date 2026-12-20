contact information for the researcher(s)
Autor of data: Filippo Faldella

Data owner: 
PSI-Center for Energy and Environmental Sciences 
Paul Scherrer Institut 
Forschungsstrasse 111
5232 Villigen PSI
Switzerland

License: CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/

Context (taken from the publication https://doi.org/10.1016/j.ijhydene.2024.07.282): 
To study the effect of pressure level and H2 content in the CH4–H2 fuel mixture on the global consumption-based turbulent flame speed (ST), data have been collected for a variety of CH4–H2 fuel compositions (from 70% to 100% H2 vol.), pressure levels ranging from 0.1 to 1.25 MPa, and preheating temperatures up to 573.15 K.  With the goal to investigate the laminar flame speed as a function of the normalized turbulence intensity, depending on the H2 content in CH4–H2 fuel blends. 

Data collection method (taken from the publication https://doi.org/10.1016/j.ijhydene.2024.07.282):
The experimental investigation was performed in a high-pressure axial-dump combustor located at the Paul Scherrer Institute in Switzerland. The current test rig configuration allowed achieving a maximum mass flow rate of 750 Nm3/h (0.3 kg/s) and a preheating temperature Tp of 823 K to deliver a maximum thermal power of 400 kW. The combustor was placed inside a high-pressure vessel capable of supporting pressures above 2.0 MPa. The combustion chamber consisted of two coaxial quartz glass tubes 320 mm in length, which are convectively cooled by air. The inner quartz glass tube (the combustor wall) diameter was 75 mm. The reactive mixture was fed to the combustor chamber via a coaxial tube of 25 mm in diameter.
Mixing of preheated air with the fuel was achieved by a jet in a co-flow arrangement, where a cross, placed 400 mm upstream of the combustion chamber inlet, equipped with an array of five jets (1 mm in diameter). These jets were uniformly distributed across the delivery tube's cross-section, providing even fuel injection. Thanks to this configuration and the premixing tube length, good mixing was achieved, as supported by the very low NOx emissions. The premixing tube was not equipped with a turbulence-generating mesh to avoid flame flashback of hydrogen-rich fuel mixtures. The flame was stabilized by a sudden radial expansion (factor 3) between the delivery tube of 25 mm diameter (d) and the combustor chamber liner of 75 mm diameter. This change in cross-section caused hot gas recirculation and locally low flow velocity, which are responsible for flame stabilization. Neither piloting flame nor swirl were applied.
Three quartz windows positioned on the pressure vessel, two side ones and one at the rear end of the reactor, provided optical access for laser diagnostics. Ignition of the lean premixed flame was achieved by means of a hydrogen torch pilot flame, which was switched-off as soon as the main flame is established. The highly turbulent nature of the flow considered in the experimental investigations was supported by Reynolds numbers (calculated at the combustion chamber inlet, considering the bulk velocity (Ub)) ranging from about 18000 to 290000. The measurement technique adopted in the study was planar laser-induced fluorescence of the hydroxyl radical (OH-PLIF). The OH mole fraction correlates well with the local burning velocity of lean hydrogen flames, therefore, the OH radical was considered as a good marker of the flame front for the investigated fuel gases. Ultraviolet laser light from a pulsed Nd:YAG/dye laser system (Quantel YG981 with TDL90) was used to sample the overlapping Q1(9.5)/Q2(7.5) line pair of the OH A-X (ν' = 1, ν'' = 0) band near 284.1 nm. An array of cylindrical lenses was used to convert the laser beam into a collimated laser sheet of about 100 mm height and 0.1 mm thickness. The laser sheet was introduced via a quartz window installed at the rear end of the rig and cuts the central plane of the combustion chamber. The LIF signal emitted by the excited OH radicals was collected by an intensified CCD camera (PCO Dicam Pro) equipped with an UV lens (Cerco, 100 mm f/2.8), a bandpass interference filter (central wavelength 325 nm, FWHM 50 nm), and located perpendicular to the laser sheet. The camera was operated with a 2x2 pixel binning. Two camera settings have been used to collect the measurement data, the resulting resolutions were 0.25 mm/pixel and 0.20 mm/pixel, respectively.

The retrevied raw data were (1) a background image (Bkg - Folders) was produced by tuning the laser wavelength away from the absorption line. (2) The raw image (Plif - Folders) were retrieved, the background image was subtracted and a correction taking into account the laser beam profile is applied, (3) filtering is implemented to suppress noise and the flame fronts are retrieved applying the Canny-edge detection method. (4) The instantaneous flame fronts are summed up to obtain the average combustion wave map. (5) The average flame front is extracted at reaction progress variable of <c ≥ 0.05, where <c ≥ 0 represents the unburned side and <c ≥ 1 represents the burned one. The ST measurement error was estimated around 8%.


The structure of files are Raw Images  PCO CamWare B16 files, 16-bit Signed, width=592 height=272) 
Readible e.g with ImageJ: run("Raw...", "open=[PATH]/Plif_0001.b16 image=[16-bit Signed] width=576 height=272 offset=999 number=0 white open use"); the dimensions of the image can be:  576x272 or 592x272 or 592x256, see *.rec or 
Exp_conditions_database.xlsx or Exp_conditions_database.csv (MS-DOS)

The background images and the raw images are stored in the two ZIP files:
EXP_1_35_Bkg.zip and EXP_1_35_Plif.zip

Each folder contains a file named Plif.rec or Bkg.rec respectively. These are text files, containing additional information on the recording and experimental settings.

Folder naming convention within the ZIP files: Experiment (EXP), Datapoint (_XX_) X=1 - 35, background images (Bkg) or Raw image (Plif)

File naming convention: Background images (Bkg) or raw image (Plif), image number (_XXXX) X=0001 - (upto 0600, Suffix (.b16)

Experimental boundary conditions are listed in Exp_conditions_database.xlsx or Exp_conditions_database.csv (MS-DOS)

Editor of the readme: Jörg Roth, joerg.roth@psi.ch
