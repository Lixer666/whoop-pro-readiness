.class public Lcom/whoop/fitness/analyzer/StorageHelper;
.super Ljava/lang/Object;
.source "StorageHelper.java"

.field private static sFoundDbPath:Ljava/lang/String;
.field private static sFileLastModified:J

.method static constructor <clinit>()V
    .registers 1
    const-string v0, ""
    sput-object v0, Lcom/whoop/fitness/analyzer/StorageHelper;->sFoundDbPath:Ljava/lang/String;
    return-void
.end method

.method public constructor <init>()V
    .registers 1
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V
    return-void
.end method

.method public static getFoundDbPath()Ljava/lang/String;
    .registers 1
    sget-object v0, Lcom/whoop/fitness/analyzer/StorageHelper;->sFoundDbPath:Ljava/lang/String;
    return-object v0
.end method

.method public static findLatestDbFile()Ljava/io/File;
    .registers 7
    .catch Ljava/lang/Exception; {:try_start_0 .. :try_end_50} :catch_52

    :try_start_0
    invoke-static {}, Landroid/os/Environment;->getExternalStorageDirectory()Ljava/io/File;
    move-result-object v0

    const/4 v1, 0x4
    new-array v1, v1, [Ljava/io/File;
    new-instance v2, Ljava/io/File;
    const-string v3, "bridge"
    invoke-direct {v2, v0, v3}, Ljava/io/File;-><init>(Ljava/io/File;Ljava/lang/String;)V
    const/4 v3, 0x0
    aput-object v2, v1, v3

    new-instance v2, Ljava/io/File;
    const-string v4, "Download/bridge"
    invoke-direct {v2, v0, v4}, Ljava/io/File;-><init>(Ljava/io/File;Ljava/lang/String;)V
    const/4 v4, 0x1
    aput-object v2, v1, v4

    new-instance v2, Ljava/io/File;
    const-string v4, "Download"
    invoke-direct {v2, v0, v4}, Ljava/io/File;-><init>(Ljava/io/File;Ljava/lang/String;)V
    const/4 v4, 0x2
    aput-object v2, v1, v4

    new-instance v2, Ljava/io/File;
    const-string v4, "Documents/Gadgetbridge"
    invoke-direct {v2, v0, v4}, Ljava/io/File;-><init>(Ljava/io/File;Ljava/lang/String;)V
    const/4 v0, 0x3
    aput-object v2, v1, v0

    const/4 v0, 0x0

    :goto_22
    array-length v2, v1
    if-ge v3, v2, :cond_50
    aget-object v2, v1, v3
    if-eqz v2, :cond_4d
    invoke-virtual {v2}, Ljava/io/File;->exists()Z
    move-result v4
    if-eqz v4, :cond_4d

    invoke-virtual {v2}, Ljava/io/File;->listFiles()[Ljava/io/File;
    move-result-object v2
    if-eqz v2, :cond_4d

    const/4 v4, 0x0
    :goto_35
    array-length v5, v2
    if-ge v4, v5, :cond_4d
    aget-object v5, v2, v4
    invoke-virtual {v5}, Ljava/io/File;->getName()Ljava/lang/String;
    move-result-object v6
    invoke-static {v6}, Lcom/whoop/fitness/analyzer/StorageHelper;->isDbName(Ljava/lang/String;)Z
    move-result v6
    if-eqz v6, :cond_4a
    if-eqz v0, :cond_49
    invoke-static {v5, v0}, Lcom/whoop/fitness/analyzer/StorageHelper;->isNewer(Ljava/io/File;Ljava/io/File;)Z
    move-result v6
    if-eqz v6, :cond_4a
    :cond_49
    move-object v0, v5
    :cond_4a
    add-int/lit8 v4, v4, 0x1
    goto :goto_35

    :cond_4d
    add-int/lit8 v3, v3, 0x1
    goto :goto_22

    :cond_50
    return-object v0
    :try_end_50
    .catch Ljava/lang/Exception; {:try_start_0 .. :try_end_50} :catch_52

    :catch_52
    move-exception v0
    const/4 v0, 0x0
    return-object v0
.end method

.method private static isDbName(Ljava/lang/String;)Z
    .registers 2
    invoke-virtual {p0}, Ljava/lang/String;->toLowerCase()Ljava/lang/String;
    move-result-object p0
    const-string v0, ".db"
    invoke-virtual {p0, v0}, Ljava/lang/String;->endsWith(Ljava/lang/String;)Z
    move-result v0
    if-eqz v0, :cond_18
    const-string v0, "-journal"
    invoke-virtual {p0, v0}, Ljava/lang/String;->endsWith(Ljava/lang/String;)Z
    move-result p0
    if-nez p0, :cond_18
    const/4 p0, 0x1
    return p0
    :cond_18
    const/4 p0, 0x0
    return p0
.end method

.method private static isNewer(Ljava/io/File;Ljava/io/File;)Z
    .registers 6
    invoke-virtual {p0}, Ljava/io/File;->lastModified()J
    move-result-wide v0
    invoke-virtual {p1}, Ljava/io/File;->lastModified()J
    move-result-wide v2
    cmp-long v0, v0, v2
    if-lez v0, :cond_c
    const/4 v0, 0x1
    return v0
    :cond_c
    const/4 v0, 0x0
    return v0
.end method

.method public static getBridgeDbJson()Ljava/lang/String;
    .registers 3
    .catch Ljava/lang/Exception; {:try_start_0 .. :try_end_20} :catch_21

    :try_start_0
    invoke-static {}, Lcom/whoop/fitness/analyzer/StorageHelper;->findLatestDbFile()Ljava/io/File;
    move-result-object v0
    if-eqz v0, :cond_1d
    invoke-virtual {v0}, Ljava/io/File;->exists()Z
    move-result v1
    if-nez v1, :cond_d
    goto :goto_1d

    :cond_d
    invoke-virtual {v0}, Ljava/io/File;->lastModified()J
    move-result-wide v1
    sput-wide v1, Lcom/whoop/fitness/analyzer/StorageHelper;->sFileLastModified:J

    invoke-virtual {v0}, Ljava/io/File;->getAbsolutePath()Ljava/lang/String;
    move-result-object v0
    sput-object v0, Lcom/whoop/fitness/analyzer/StorageHelper;->sFoundDbPath:Ljava/lang/String;

    const/4 v1, 0x0
    const/4 v2, 0x1
    invoke-static {v0, v1, v2}, Landroid/database/sqlite/SQLiteDatabase;->openDatabase(Ljava/lang/String;Landroid/database/sqlite/SQLiteDatabase$CursorFactory;I)Landroid/database/sqlite/SQLiteDatabase;
    move-result-object v0

    invoke-static {v0}, Lcom/whoop/fitness/analyzer/StorageHelper;->extractMetrics(Landroid/database/sqlite/SQLiteDatabase;)Ljava/lang/String;
    move-result-object v1
    invoke-virtual {v0}, Landroid/database/sqlite/SQLiteDatabase;->close()V
    return-object v1

    :cond_1d
    :goto_1d
    const-string v0, ""
    return-object v0
    :try_end_20
    .catch Ljava/lang/Exception; {:try_start_0 .. :try_end_20} :catch_21

    :catch_21
    move-exception v0
    new-instance v1, Ljava/lang/StringBuilder;
    invoke-direct {v1}, Ljava/lang/StringBuilder;-><init>()V
    const-string v2, "{\"error\":\""
    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v0}, Ljava/lang/Exception;->getMessage()Ljava/lang/String;
    move-result-object v0
    invoke-virtual {v1, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    const-string v0, "\"}"
    invoke-virtual {v1, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;
    move-result-object v0
    return-object v0
.end method

.method private static extractMetrics(Landroid/database/sqlite/SQLiteDatabase;)Ljava/lang/String;
    .registers 16
    .catch Ljava/lang/Exception; {:try_start_0 .. :try_end_150} :catch_152

    :try_start_0
    const-string v0, "SELECT LEVEL FROM BATTERY_LEVEL ORDER BY TIMESTAMP DESC LIMIT 1"
    const/4 v1, 0x0
    invoke-virtual {p0, v0, v1}, Landroid/database/sqlite/SQLiteDatabase;->rawQuery(Ljava/lang/String;[Ljava/lang/String;)Landroid/database/Cursor;
    move-result-object v0

    const/16 v2, 0x2c
    if-eqz v0, :cond_1c
    invoke-interface {v0}, Landroid/database/Cursor;->moveToFirst()Z
    move-result v3
    if-eqz v3, :cond_19
    const/4 v3, 0x0
    invoke-interface {v0, v3}, Landroid/database/Cursor;->getInt(I)I
    move-result v2
    :cond_19
    invoke-interface {v0}, Landroid/database/Cursor;->close()V

    :cond_1c
    const-string v0, "SELECT SLEEP_SCORE, DEEP_PART, SLEEP_EFFICIENCY, WAKE_COUNT, BED_TIME, RISING_TIME, AVG_HEART_RATE, AVG_HRV FROM HUAWEI_SLEEP_STATS_SAMPLE ORDER BY BED_TIME DESC LIMIT 1"
    invoke-virtual {p0, v0, v1}, Landroid/database/sqlite/SQLiteDatabase;->rawQuery(Ljava/lang/String;[Ljava/lang/String;)Landroid/database/Cursor;
    move-result-object v0

    const/16 v3, 0x56
    const/16 v4, 0x40
    const/16 v7, 0x37
    const/16 v8, 0x4b
    const-wide/16 v9, 0x0
    const-wide/16 v11, 0x0

    if-eqz v0, :cond_57
    invoke-interface {v0}, Landroid/database/Cursor;->moveToFirst()Z
    move-result v13
    if-eqz v13, :cond_54
    const/4 v3, 0x0
    invoke-interface {v0, v3}, Landroid/database/Cursor;->getInt(I)I
    move-result v3
    const/4 v4, 0x1
    invoke-interface {v0, v4}, Landroid/database/Cursor;->getInt(I)I
    move-result v4
    const/4 v5, 0x4
    invoke-interface {v0, v5}, Landroid/database/Cursor;->getLong(I)J
    move-result-wide v9
    const/4 v5, 0x5
    invoke-interface {v0, v5}, Landroid/database/Cursor;->getLong(I)J
    move-result-wide v11
    const/4 v5, 0x6
    invoke-interface {v0, v5}, Landroid/database/Cursor;->getInt(I)I
    move-result v7
    const/4 v5, 0x7
    invoke-interface {v0, v5}, Landroid/database/Cursor;->getInt(I)I
    move-result v8
    :cond_54
    invoke-interface {v0}, Landroid/database/Cursor;->close()V

    :cond_57
    const-string v0, "SELECT COUNT(*) FROM HUAWEI_WORKOUT_SUMMARY_SAMPLE"
    invoke-virtual {p0, v0, v1}, Landroid/database/sqlite/SQLiteDatabase;->rawQuery(Ljava/lang/String;[Ljava/lang/String;)Landroid/database/Cursor;
    move-result-object v0
    const/4 v5, 0x0
    if-eqz v0, :cond_70
    invoke-interface {v0}, Landroid/database/Cursor;->moveToFirst()Z
    move-result v6
    if-eqz v6, :cond_6d
    const/4 v5, 0x0
    invoke-interface {v0, v5}, Landroid/database/Cursor;->getInt(I)I
    move-result v5
    :cond_6d
    invoke-interface {v0}, Landroid/database/Cursor;->close()V

    :cond_70
    const-string v0, "SELECT CALORIES, TOTAL_TIME FROM HUAWEI_WORKOUT_SUMMARY_SAMPLE ORDER BY START_TIMESTAMP DESC LIMIT 1"
    invoke-virtual {p0, v0, v1}, Landroid/database/sqlite/SQLiteDatabase;->rawQuery(Ljava/lang/String;[Ljava/lang/String;)Landroid/database/Cursor;
    move-result-object v0
    const/4 v13, 0x0
    const/4 v14, 0x0
    if-eqz v0, :cond_8c
    invoke-interface {v0}, Landroid/database/Cursor;->moveToFirst()Z
    move-result v6
    if-eqz v6, :cond_89
    const/4 v13, 0x0
    invoke-interface {v0, v13}, Landroid/database/Cursor;->getInt(I)I
    move-result v13
    const/4 v14, 0x1
    invoke-interface {v0, v14}, Landroid/database/Cursor;->getInt(I)I
    move-result v14
    :cond_89
    invoke-interface {v0}, Landroid/database/Cursor;->close()V

    :cond_8c
    sub-long/2addr v11, v9
    const-wide/32 v9, 0xea60
    div-long/2addr v11, v9
    long-to-int v0, v11
    div-int/lit8 v6, v0, 0x3c
    rem-int/lit8 v0, v0, 0x3c
    div-int/lit8 v14, v14, 0x3c

    new-instance v9, Ljava/lang/StringBuilder;
    invoke-direct {v9}, Ljava/lang/StringBuilder;-><init>()V
    const-string v10, "{\"battery\":"
    invoke-virtual {v9, v10}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v9, v2}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;
    const-string v2, ",\"sleep_score\":"
    invoke-virtual {v9, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v9, v3}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;
    const-string v2, ",\"deep_sleep\":"
    invoke-virtual {v9, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v9, v4}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;
    const-string v2, ",\"sleep_hrs\":"
    invoke-virtual {v9, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v9, v6}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;
    const-string v2, ",\"sleep_mins\":"
    invoke-virtual {v9, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v9, v0}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;
    const-string v0, ",\"rhr\":"
    invoke-virtual {v9, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v9, v7}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;
    const-string v0, ",\"hrv\":"
    invoke-virtual {v9, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v9, v8}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;
    const-string v0, ",\"last_workout_cal\":"
    invoke-virtual {v9, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v9, v13}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;
    const-string v0, ",\"last_workout_min\":"
    invoke-virtual {v9, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v9, v14}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;
    const-string v0, ",\"total_workouts\":"
    invoke-virtual {v9, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v9, v5}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    # Workouts array (last 14 days / 20 records)
    const-string v0, ",\"workouts\":["
    invoke-virtual {v9, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    const-string v0, "SELECT START_TIMESTAMP, END_TIMESTAMP, CALORIES, TOTAL_TIME, TYPE, MIN_HEART_RATE_PEAK, MAX_HEART_RATE_PEAK FROM HUAWEI_WORKOUT_SUMMARY_SAMPLE WHERE TYPE = -116 ORDER BY START_TIMESTAMP DESC LIMIT 20"
    invoke-virtual {p0, v0, v1}, Landroid/database/sqlite/SQLiteDatabase;->rawQuery(Ljava/lang/String;[Ljava/lang/String;)Landroid/database/Cursor;
    move-result-object v0
    if-eqz v0, :cond_w_done
    const/4 v2, 0x0
    :goto_w_loop
    invoke-interface {v0}, Landroid/database/Cursor;->moveToNext()Z
    move-result v3
    if-eqz v3, :cond_w_close
    if-lez v2, :cond_w_first
    const-string v3, ","
    invoke-virtual {v9, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    :cond_w_first
    const-string v3, "{\"start\":"
    invoke-virtual {v9, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    const/4 v3, 0x0
    invoke-interface {v0, v3}, Landroid/database/Cursor;->getLong(I)J
    move-result-wide v3
    invoke-virtual {v9, v3, v4}, Ljava/lang/StringBuilder;->append(J)Ljava/lang/StringBuilder;
    const-string v3, ",\"end\":"
    invoke-virtual {v9, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    const/4 v3, 0x1
    invoke-interface {v0, v3}, Landroid/database/Cursor;->getLong(I)J
    move-result-wide v3
    invoke-virtual {v9, v3, v4}, Ljava/lang/StringBuilder;->append(J)Ljava/lang/StringBuilder;
    const-string v3, ",\"cal\":"
    invoke-virtual {v9, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    const/4 v3, 0x2
    invoke-interface {v0, v3}, Landroid/database/Cursor;->getInt(I)I
    move-result v3
    invoke-virtual {v9, v3}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;
    const-string v3, ",\"min\":"
    invoke-virtual {v9, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    const/4 v3, 0x3
    invoke-interface {v0, v3}, Landroid/database/Cursor;->getInt(I)I
    move-result v3
    div-int/lit8 v3, v3, 0x3c
    invoke-virtual {v9, v3}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;
    const-string v3, ",\"type\":"
    invoke-virtual {v9, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    const/4 v3, 0x4
    invoke-interface {v0, v3}, Landroid/database/Cursor;->getInt(I)I
    move-result v3
    invoke-virtual {v9, v3}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;
    const-string v3, ",\"min_hr\":"
    invoke-virtual {v9, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    const/4 v3, 0x5
    invoke-interface {v0, v3}, Landroid/database/Cursor;->getInt(I)I
    move-result v3
    invoke-virtual {v9, v3}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;
    const-string v3, ",\"max_hr\":"
    invoke-virtual {v9, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    const/4 v3, 0x6
    invoke-interface {v0, v3}, Landroid/database/Cursor;->getInt(I)I
    move-result v3
    invoke-virtual {v9, v3}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;
    const-string v3, "}"
    invoke-virtual {v9, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    add-int/lit8 v2, v2, 0x1
    goto :goto_w_loop
    :cond_w_close
    invoke-interface {v0}, Landroid/database/Cursor;->close()V
    :cond_w_done
    const-string v0, "]"
    invoke-virtual {v9, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    # Sleeps array (last 7 nights)
    const-string v0, ",\"sleeps\":["
    invoke-virtual {v9, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    const-string v0, "SELECT BED_TIME, RISING_TIME, SLEEP_SCORE, DEEP_PART, AVG_HEART_RATE, AVG_HRV FROM HUAWEI_SLEEP_STATS_SAMPLE ORDER BY BED_TIME DESC LIMIT 7"
    invoke-virtual {p0, v0, v1}, Landroid/database/sqlite/SQLiteDatabase;->rawQuery(Ljava/lang/String;[Ljava/lang/String;)Landroid/database/Cursor;
    move-result-object v0
    if-eqz v0, :cond_s_done
    const/4 v2, 0x0
    :goto_s_loop
    invoke-interface {v0}, Landroid/database/Cursor;->moveToNext()Z
    move-result v3
    if-eqz v3, :cond_s_close
    if-lez v2, :cond_s_first
    const-string v3, ","
    invoke-virtual {v9, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    :cond_s_first
    const-string v3, "{\"bed\":"
    invoke-virtual {v9, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    const/4 v3, 0x0
    invoke-interface {v0, v3}, Landroid/database/Cursor;->getLong(I)J
    move-result-wide v3
    invoke-virtual {v9, v3, v4}, Ljava/lang/StringBuilder;->append(J)Ljava/lang/StringBuilder;
    const-string v3, ",\"rise\":"
    invoke-virtual {v9, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    const/4 v3, 0x1
    invoke-interface {v0, v3}, Landroid/database/Cursor;->getLong(I)J
    move-result-wide v3
    invoke-virtual {v9, v3, v4}, Ljava/lang/StringBuilder;->append(J)Ljava/lang/StringBuilder;
    const-string v3, ",\"score\":"
    invoke-virtual {v9, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    const/4 v3, 0x2
    invoke-interface {v0, v3}, Landroid/database/Cursor;->getInt(I)I
    move-result v3
    invoke-virtual {v9, v3}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;
    const-string v3, ",\"deep\":"
    invoke-virtual {v9, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    const/4 v3, 0x3
    invoke-interface {v0, v3}, Landroid/database/Cursor;->getInt(I)I
    move-result v3
    invoke-virtual {v9, v3}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;
    const-string v3, ",\"rhr\":"
    invoke-virtual {v9, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    const/4 v3, 0x4
    invoke-interface {v0, v3}, Landroid/database/Cursor;->getInt(I)I
    move-result v3
    invoke-virtual {v9, v3}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;
    const-string v3, ",\"hrv\":"
    invoke-virtual {v9, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    const/4 v3, 0x5
    invoke-interface {v0, v3}, Landroid/database/Cursor;->getInt(I)I
    move-result v3
    invoke-virtual {v9, v3}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;
    const-string v3, "}"
    invoke-virtual {v9, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    add-int/lit8 v2, v2, 0x1
    goto :goto_s_loop
    :cond_s_close
    invoke-interface {v0}, Landroid/database/Cursor;->close()V
    :cond_s_done
    const-string v0, "]"
    invoke-virtual {v9, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    # Stress array (last 6 samples)
    const-string v0, ",\"stresses\":["
    invoke-virtual {v9, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    const-string v0, "SELECT TIMESTAMP, STRESS FROM HUAWEI_STRESS_SAMPLE ORDER BY TIMESTAMP DESC LIMIT 6"
    invoke-virtual {p0, v0, v1}, Landroid/database/sqlite/SQLiteDatabase;->rawQuery(Ljava/lang/String;[Ljava/lang/String;)Landroid/database/Cursor;
    move-result-object v0
    if-eqz v0, :cond_st_done
    const/4 v2, 0x0
    :goto_st_loop
    invoke-interface {v0}, Landroid/database/Cursor;->moveToNext()Z
    move-result v3
    if-eqz v3, :cond_st_close
    if-lez v2, :cond_st_first
    const-string v3, ","
    invoke-virtual {v9, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    :cond_st_first
    const-string v3, "{\"ts\":"
    invoke-virtual {v9, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    const/4 v3, 0x0
    invoke-interface {v0, v3}, Landroid/database/Cursor;->getLong(I)J
    move-result-wide v3
    invoke-virtual {v9, v3, v4}, Ljava/lang/StringBuilder;->append(J)Ljava/lang/StringBuilder;
    const-string v3, ",\"val\":"
    invoke-virtual {v9, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    const/4 v3, 0x1
    invoke-interface {v0, v3}, Landroid/database/Cursor;->getInt(I)I
    move-result v3
    invoke-virtual {v9, v3}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;
    const-string v3, "}"
    invoke-virtual {v9, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    add-int/lit8 v2, v2, 0x1
    goto :goto_st_loop
    :cond_st_close
    invoke-interface {v0}, Landroid/database/Cursor;->close()V
    :cond_st_done
    const-string v0, "]"
    invoke-virtual {v9, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;


    # file_last_modified
    const-string v0, ",\"file_last_modified\":"
    invoke-virtual {v9, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    sget-wide v2, Lcom/whoop/fitness/analyzer/StorageHelper;->sFileLastModified:J
    invoke-virtual {v9, v2, v3}, Ljava/lang/StringBuilder;->append(J)Ljava/lang/StringBuilder;

    # steps today
    const-string v0, "SELECT COALESCE(SUM(STEPS), 0) FROM HUAWEI_ACTIVITY_SAMPLE WHERE STEPS > 0 AND TIMESTAMP >= (SELECT COALESCE(MAX(RISING_TIME)/1000, 0) FROM HUAWEI_SLEEP_STATS_SAMPLE)"
    invoke-virtual {p0, v0, v1}, Landroid/database/sqlite/SQLiteDatabase;->rawQuery(Ljava/lang/String;[Ljava/lang/String;)Landroid/database/Cursor;
    move-result-object v0
    const/4 v2, 0x0
    if-eqz v0, :cond_steps_done
    invoke-interface {v0}, Landroid/database/Cursor;->moveToFirst()Z
    move-result v3
    if-eqz v3, :cond_steps_close
    const/4 v3, 0x0
    invoke-interface {v0, v3}, Landroid/database/Cursor;->getInt(I)I
    move-result v2
    :cond_steps_close
    invoke-interface {v0}, Landroid/database/Cursor;->close()V
    :cond_steps_done
    const-string v0, ",\"steps\":"
    invoke-virtual {v9, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v9, v2}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    # rem_sleep_min
    const-string v0, "SELECT COUNT(*) FROM HUAWEI_SLEEP_STAGE_SAMPLE WHERE STAGE = 3 AND TIMESTAMP >= (SELECT COALESCE(MAX(BED_TIME)/1000, 0) FROM HUAWEI_SLEEP_STATS_SAMPLE)"
    invoke-virtual {p0, v0, v1}, Landroid/database/sqlite/SQLiteDatabase;->rawQuery(Ljava/lang/String;[Ljava/lang/String;)Landroid/database/Cursor;
    move-result-object v0
    const/4 v2, 0x0
    if-eqz v0, :cond_rem_done
    invoke-interface {v0}, Landroid/database/Cursor;->moveToFirst()Z
    move-result v3
    if-eqz v3, :cond_rem_close
    const/4 v3, 0x0
    invoke-interface {v0, v3}, Landroid/database/Cursor;->getInt(I)I
    move-result v2
    :cond_rem_close
    invoke-interface {v0}, Landroid/database/Cursor;->close()V
    :cond_rem_done
    const-string v0, ",\"rem_sleep_min\":"
    invoke-virtual {v9, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v9, v2}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    # spo2_avg
    const-string v0, "SELECT COALESCE(AVG_OXYGEN_SATURATION, 98) FROM HUAWEI_SLEEP_STATS_SAMPLE ORDER BY BED_TIME DESC LIMIT 1"
    invoke-virtual {p0, v0, v1}, Landroid/database/sqlite/SQLiteDatabase;->rawQuery(Ljava/lang/String;[Ljava/lang/String;)Landroid/database/Cursor;
    move-result-object v0
    const/16 v2, 0x62
    if-eqz v0, :cond_spo2_done
    invoke-interface {v0}, Landroid/database/Cursor;->moveToFirst()Z
    move-result v3
    if-eqz v3, :cond_spo2_close
    const/4 v3, 0x0
    invoke-interface {v0, v3}, Landroid/database/Cursor;->getInt(I)I
    move-result v2
    :cond_spo2_close
    invoke-interface {v0}, Landroid/database/Cursor;->close()V
    :cond_spo2_done
    const-string v0, ",\"spo2_avg\":"
    invoke-virtual {v9, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v9, v2}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    # high_hr_min (>145 bpm)
    const-string v0, "SELECT COUNT(*) / 12 FROM HUAWEI_WORKOUT_DATA_SAMPLE WHERE HEART_RATE > 145 AND WORKOUT_ID = (SELECT WORKOUT_ID FROM HUAWEI_WORKOUT_SUMMARY_SAMPLE WHERE TYPE = -116 ORDER BY START_TIMESTAMP DESC LIMIT 1)"
    invoke-virtual {p0, v0, v1}, Landroid/database/sqlite/SQLiteDatabase;->rawQuery(Ljava/lang/String;[Ljava/lang/String;)Landroid/database/Cursor;
    move-result-object v0
    const/4 v2, 0x0
    if-eqz v0, :cond_hhr_done
    invoke-interface {v0}, Landroid/database/Cursor;->moveToFirst()Z
    move-result v3
    if-eqz v3, :cond_hhr_close
    const/4 v3, 0x0
    invoke-interface {v0, v3}, Landroid/database/Cursor;->getInt(I)I
    move-result v2
    :cond_hhr_close
    invoke-interface {v0}, Landroid/database/Cursor;->close()V
    :cond_hhr_done
    const-string v0, ",\"high_hr_min\":"
    invoke-virtual {v9, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v9, v2}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    # latest_record_ts
    const-string v0, "SELECT COALESCE(MAX(TIMESTAMP), 0) FROM HUAWEI_ACTIVITY_SAMPLE"
    invoke-virtual {p0, v0, v1}, Landroid/database/sqlite/SQLiteDatabase;->rawQuery(Ljava/lang/String;[Ljava/lang/String;)Landroid/database/Cursor;
    move-result-object v0
    const-wide/16 v2, 0x0
    if-eqz v0, :cond_lts_done
    invoke-interface {v0}, Landroid/database/Cursor;->moveToFirst()Z
    move-result v4
    if-eqz v4, :cond_lts_close
    const/4 v4, 0x0
    invoke-interface {v0, v4}, Landroid/database/Cursor;->getLong(I)J
    move-result-wide v2
    :cond_lts_close
    invoke-interface {v0}, Landroid/database/Cursor;->close()V
    :cond_lts_done
    const-string v0, ",\"latest_record_ts\":"
    invoke-virtual {v9, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v9, v2, v3}, Ljava/lang/StringBuilder;->append(J)Ljava/lang/StringBuilder;

    const-string v0, "}"
    invoke-virtual {v9, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v9}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;
    move-result-object v0
    return-object v0
    :try_end_150
    .catch Ljava/lang/Exception; {:try_start_0 .. :try_end_150} :catch_152

    :catch_152
    move-exception v0
    new-instance v1, Ljava/lang/StringBuilder;
    invoke-direct {v1}, Ljava/lang/StringBuilder;-><init>()V
    const-string v2, "{\"error\":\""
    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v0}, Ljava/lang/Exception;->getMessage()Ljava/lang/String;
    move-result-object v0
    invoke-virtual {v1, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    const-string v0, "\"}"
    invoke-virtual {v1, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;
    move-result-object v0
    return-object v0
.end method


.method public static savePref(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)V
    .registers 5
    const-string v0, "whoop_prefs"
    const/4 v1, 0x0
    invoke-virtual {p0, v0, v1}, Landroid/content/Context;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;
    move-result-object v0
    invoke-interface {v0}, Landroid/content/SharedPreferences;->edit()Landroid/content/SharedPreferences$Editor;
    move-result-object v0
    invoke-interface {v0, p1, p2}, Landroid/content/SharedPreferences$Editor;->putString(Ljava/lang/String;Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;
    move-result-object v0
    invoke-interface {v0}, Landroid/content/SharedPreferences$Editor;->apply()V
    return-void
.end method

.method public static getPref(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    .registers 5
    const-string v0, "whoop_prefs"
    const/4 v1, 0x0
    invoke-virtual {p0, v0, v1}, Landroid/content/Context;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;
    move-result-object v0
    invoke-interface {v0, p1, p2}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v0
    return-object v0
.end method
