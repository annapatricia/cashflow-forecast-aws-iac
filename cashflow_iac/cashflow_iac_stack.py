from aws_cdk import (
    Stack,
    RemovalPolicy,
    aws_s3 as s3,
    aws_iam as iam,
    aws_glue as glue,
    aws_athena as athena,
)
from constructs import Construct


class CashflowIacStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, **kwargs):
        super().__init__(scope, construct_id, **kwargs)

        # S3 bucket (camadas por prefix: raw/, curated/, outputs/)
        bucket = s3.Bucket(
            self, "CashflowBucket",
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            versioned=True,
            encryption=s3.BucketEncryption.S3_MANAGED,
            removal_policy=RemovalPolicy.DESTROY,  # demo
            auto_delete_objects=True,              # demo
        )

        # IAM Role para Glue Jobs
        glue_role = iam.Role(
            self, "GlueJobRole",
            assumed_by=iam.ServicePrincipal("glue.amazonaws.com")
        )
        glue_role.add_managed_policy(
            iam.ManagedPolicy.from_aws_managed_policy_name("service-role/AWSGlueServiceRole")
        )

        # Permissão demo (depois restringimos por prefix)
        bucket.grant_read_write(glue_role)

        # Glue Data Catalog: Database
        glue.CfnDatabase(
            self, "CashflowGlueDb",
            catalog_id=self.account,
            database_input=glue.CfnDatabase.DatabaseInputProperty(
                name="cashflow_db"
            ),
        )

        # Athena WorkGroup (resultado das queries)
        athena.CfnWorkGroup(
            self, "CashflowAthenaWG",
            name="cashflow_wg",
            work_group_configuration=athena.CfnWorkGroup.WorkGroupConfigurationProperty(
                enforce_work_group_configuration=True,
                result_configuration=athena.CfnWorkGroup.ResultConfigurationProperty(
                    output_location=f"s3://{bucket.bucket_name}/athena-results/"
                ),
            ),
        )
        # Glue Crawler para catalogar os CSVs em raw/
        glue.CfnCrawler(
            self, "CashflowCrawler",
            name="cashflow_raw_crawler",
            role=glue_role.role_arn,
            database_name="cashflow_db",
            targets=glue.CfnCrawler.TargetsProperty(
                s3_targets=[
                    glue.CfnCrawler.S3TargetProperty(
                        path=f"s3://{bucket.bucket_name}/raw/transactions/"
                    ),
                    glue.CfnCrawler.S3TargetProperty(
                        path=f"s3://{bucket.bucket_name}/raw/settlement_rules/"
                    ),
                ]
            ),
            schema_change_policy=glue.CfnCrawler.SchemaChangePolicyProperty(
                update_behavior="UPDATE_IN_DATABASE",
                delete_behavior="DEPRECATE_IN_DATABASE"
            ),
            recrawl_policy=glue.CfnCrawler.RecrawlPolicyProperty(
                recrawl_behavior="CRAWL_EVERYTHING"
            ),
        )